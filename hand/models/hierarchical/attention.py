"""Cross-attention over several visual memories.

`MultiMemoryAttention` keeps the parameter names of the inherited CustomMultiHeadAttention
(in_proj_q / in_proj_k / in_proj_v / out_proj), so the flat model's cross-attention weights load
into it unchanged. For each memory level it computes an ordinary multi-head attention read with
the SAME query; the per-level reads are then combined by the caller (decoder.py):

  gate   : c_t = sum_l g_{t,l} a_{t,l},  g_t = softmax(W_g q_t + b)     (H1 / H3)
  concat : one softmax over the union of all levels' positions, each level's keys offset by a
           learned level embedding (the "flat multi-scale memory" control)

Key/value projections are shared across levels unless `separate_kv` is set, in which case each
non-region level gets its own pair (initialised from the region pair when a checkpoint loads).
Per-level K/V are cached once per document at inference (`use_mem_cache`).
"""
import torch
from torch import softmax
from torch.nn import Linear, ModuleDict

from hand.models.baseline.attention import CustomMultiHeadAttention


class MultiMemoryAttention(CustomMultiHeadAttention):
    def __init__(self, embed_dim, num_heads, dropout=0.0, levels=("region",), separate_kv=False):
        super().__init__(embed_dim, num_heads, dropout=dropout, proj_value=True)
        self.levels = list(levels)
        self.separate_kv = separate_kv
        if separate_kv:
            self.level_k = ModuleDict({l: Linear(embed_dim, embed_dim) for l in self.levels if l != "region"})
            self.level_v = ModuleDict({l: Linear(embed_dim, embed_dim) for l in self.levels if l != "region"})

    def reset_mem_kv_cache(self):
        self._mem_kv = None
        self._lvl_kv = {}

    def _kv(self, name, mem, b, use_mem_cache):
        cache = getattr(self, "_lvl_kv", None)
        if cache is None:
            cache = self._lvl_kv = {}
        s = mem.size(0)
        if use_mem_cache and name in cache and cache[name][0].size(1) == s and cache[name][0].size(0) == b * self.num_heads:
            return cache[name]
        if self.separate_kv and name != "region":
            k, v = self.level_k[name](mem), self.level_v[name](mem)
        else:
            k, v = self.in_proj_k(mem), self.in_proj_v(mem)
        k = k.reshape(s, b * self.num_heads, self.head_dim).transpose(0, 1)
        v = v.reshape(s, b * self.num_heads, self.head_dim).transpose(0, 1)
        if use_mem_cache:
            cache[name] = (k, v)
        return k, v

    def _attend(self, q, k, v, key_padding_mask, b, t, s, coverage_bias=None):
        if self.training and coverage_bias is None:
            # Training: fused scaled-dot-product attention (no stored T x S score matrix; the
            # local memory of a triple page has ~49k positions). Same function as the explicit
            # path below up to floating-point order; q is already scaled, hence scale=1.
            qh = q.view(b, self.num_heads, t, self.head_dim)
            kh = k.view(b, self.num_heads, s, self.head_dim)
            vh = v.view(b, self.num_heads, s, self.head_dim)
            mask = None if key_padding_mask is None else (~key_padding_mask).view(b, 1, 1, s)
            out = torch.nn.functional.scaled_dot_product_attention(
                qh, kh, vh, attn_mask=mask, dropout_p=self.dropout.p, scale=1.0)
            return out.reshape(b * self.num_heads, t, self.head_dim), None
        w = torch.bmm(q, k.transpose(1, 2))
        if coverage_bias is not None:
            cb = coverage_bias.unsqueeze(1).unsqueeze(1).expand(b, self.num_heads, 1, s).reshape(b * self.num_heads, 1, s)
            w = w - cb
        if key_padding_mask is not None:
            w = w.view(b, self.num_heads, t, s).masked_fill(key_padding_mask.unsqueeze(1).unsqueeze(2), float("-inf"))
            w = w.view(b * self.num_heads, t, s)
        w = torch.clamp(w, min=-1e4, max=1e4)
        w_raw = softmax(w, dim=-1)
        w_raw = torch.where(torch.isnan(w_raw), torch.full_like(w_raw, 1.0 / s), w_raw)
        out = torch.bmm(self.dropout(w_raw), v)                       # (B*h, T, hd)
        return out, w_raw

    def read_levels(self, query, memories, use_mem_cache=False, coverage_bias=None):
        """query (T, B, C); memories: list of (name, mem (S, B, C), key_padding_mask (B, S)).
        Returns per-level reads (L, T, B, C) BEFORE out_proj, and per-level head-averaged weights
        [(B, T, S_l)]."""
        t, b, c = query.size()
        q = (self.in_proj_q(query) * self.scale_factor).reshape(t, b * self.num_heads, self.head_dim).transpose(0, 1)
        reads, weights = [], []
        for name, mem, mask in memories:
            k, v = self._kv(name, mem, b, use_mem_cache)
            out, w = self._attend(q, k, v, mask, b, t, mem.size(0),
                                  coverage_bias if name == "region" else None)
            reads.append(out.transpose(0, 1).contiguous().view(t, b, c))
            weights.append(None if w is None else w.view(b, self.num_heads, t, -1).mean(dim=1))
        return torch.stack(reads, dim=0), weights
