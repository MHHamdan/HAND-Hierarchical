"""Hierarchical HAND decoder.

Subclasses the inherited GlobalHTADecoder (DAN-derived, CeCILL-C) and replaces only the
cross-attention sub-layer of each of its decoder layers. Everything else -- token embedding,
1D positional encoding, banded causal self-attention (w = 100), FFN, post-norm, output layer,
the fast single-step masks -- is the inherited code. Parameter names are unchanged, so a flat
checkpoint loads strictly into the inherited part.

Per decoder layer l and step t, with q_t the post-self-attention state:
  a_{t,k} = MHA(q_t, M_k)                      k in the enabled levels (local, region, doc)
  gate   : c_t = W_o sum_k g_{t,k} a_{t,k},    g_t = softmax(W_g^l q_t + b^l)
  concat : c_t = MHA(q_t, [M_local + e_local ; M_region + e_region ; M_doc + e_doc])
W_g^l is zero-initialised and b^l puts `hier_region_bias` on the region level, so at
initialisation g_t is a constant close to (0, 1, 0) and the model starts near the flat one.

Routing diagnostics: with `record_routing = True` the decoder keeps, for its last call, the
per-layer gate values (gate mode) or per-level attention mass (concat mode), shape
(layers, T, B, L).
"""
import torch
from torch import relu
from torch.nn import Conv2d, Module, ModuleList, Linear, Parameter
from torch.nn.init import zeros_

from hand.models.baseline.attention import GlobalDecoderLayer, GlobalAttDecoder
from hand.models.baseline.dan_decoder import GlobalHTADecoder
from hand.models.hierarchical.attention import MultiMemoryAttention
from hand.models.hierarchical.memories import build_doc, build_local, flatten_mem, level_mask

LEVEL_ORDER = ("local", "region", "doc")


class HierDecoderLayer(GlobalDecoderLayer):
    def __init__(self, params, levels):
        super().__init__(params)
        self.levels = levels
        self.fusion = params.get("hier_fusion", "gate")
        self.att = MultiMemoryAttention(self.emb_dim, params["dec_num_heads"], dropout=params["dec_att_dropout"],
                                        levels=levels, separate_kv=params.get("hier_separate_kv", False))
        if self.fusion == "gate" and len(levels) > 1:
            self.att_gate = Linear(self.emb_dim, len(levels))
            zeros_(self.att_gate.weight)
            with torch.no_grad():
                self.att_gate.bias.zero_()
                if "region" in levels:
                    self.att_gate.bias[levels.index("region")] = params.get("hier_region_bias", 3.0)
        self.last_routing = None

    def forward(self, tgt, memories, tgt_mask=None, tgt_key_padding_mask=None, predict_last_n_only=None,
                coverage_bias=None, use_mem_cache=False, record_routing=False):
        self_att_query = tgt[-predict_last_n_only:] if predict_last_n_only else tgt
        tgt2, weights_self = self.self_att(self_att_query, tgt, tgt, attn_mask=tgt_mask,
                                           key_padding_mask=tgt_key_padding_mask, output_weights=True)
        tgt = self_att_query + self.dropout(tgt2)
        tgt = self.norm1(tgt)
        q = tgt

        if self.fusion == "concat" and len(memories) > 1:
            names = [m[0] for m in memories]
            mem = torch.cat([m[1] for m in memories], dim=0)
            mask = torch.cat([m[2] for m in memories], dim=1)
            reads, w = self.att.read_levels(q, [("concat", mem, mask)], use_mem_cache=use_mem_cache)
            ctx = reads[0]
            w = w[0]
            sizes = [m[1].size(0) for m in memories]
            per_level = list(torch.split(w, sizes, dim=-1)) if w is not None else [None] * len(sizes)
            weights = per_level[names.index("region")] if "region" in names else per_level[0]
            if record_routing and w is not None:
                self.last_routing = torch.stack([p.sum(-1) for p in per_level], dim=-1).transpose(0, 1).detach()
        else:
            reads, per_level = self.att.read_levels(q, memories, use_mem_cache=use_mem_cache,
                                                    coverage_bias=coverage_bias)
            if len(memories) > 1:
                g = torch.softmax(self.att_gate(q).float(), dim=-1).to(reads.dtype)   # (T, B, L)
                ctx = (reads * g.permute(2, 0, 1).unsqueeze(-1)).sum(dim=0)
                if record_routing:
                    self.last_routing = g.detach()
            else:
                ctx = reads[0]
            names = [m[0] for m in memories]
            weights = per_level[names.index("region")] if "region" in names else per_level[0]
        tgt2 = self.att.out_proj(ctx)

        tgt = q + self.dropout(tgt2)
        tgt = self.norm2(tgt)
        tgt2 = self.linear2(self.dropout(relu(self.linear1(tgt))))
        tgt = tgt + self.dropout(tgt2)
        tgt = self.norm3(tgt)
        return tgt, weights, weights_self


class HierAttDecoder(GlobalAttDecoder):
    def __init__(self, params, levels):
        Module.__init__(self)
        self.num_layers = params["dec_num_layers"]
        self.decoder_layers = ModuleList([HierDecoderLayer(params, levels) for _ in range(self.num_layers)])
        if params.get("dec_share_memory_kv"):
            shared_k = Linear(params["enc_dim"], params["enc_dim"])
            shared_v = Linear(params["enc_dim"], params["enc_dim"])
            for layer in self.decoder_layers:
                layer.att.in_proj_k = shared_k
                layer.att.in_proj_v = shared_v
        self.elastic_depths = None
        self.record_routing = False

    def forward(self, tgt, memory_key, memory_value, tgt_mask, memory_mask, tgt_key_padding_mask,
                memory_key_padding_mask, use_cache=False, cache=None, predict_last_n_only=False,
                keep_all_weights=False, depth=None, coverage_bias=None, use_mem_cache=False):
        # Same signature as the inherited GlobalAttDecoder.forward, so the inherited
        # GlobalHTADecoder.forward drives this stack unchanged. memory_key / memory_key_padding_mask
        # are the region memory and its mask; the other levels come from the owning decoder.
        memories = self._memories_fn(memory_key, memory_key_padding_mask)
        output = tgt
        cache_t = []
        all_weights = {"self": [], "mix": []}
        weights = None
        for i, layer in enumerate(self.decoder_layers):
            output, weights, weights_self = layer(output, memories, tgt_mask=tgt_mask,
                                                  tgt_key_padding_mask=tgt_key_padding_mask,
                                                  predict_last_n_only=predict_last_n_only,
                                                  coverage_bias=coverage_bias, use_mem_cache=use_mem_cache,
                                                  record_routing=self.record_routing)
            if use_cache:
                cache_t.append(output)
                if cache is not None:
                    output = torch.cat([cache[i], output], dim=0)
            if keep_all_weights:
                all_weights["self"].append(weights_self)
                all_weights["mix"].append(weights)
        if use_cache:
            cache = torch.cat([cache, torch.stack(cache_t, dim=0)], dim=1) if cache is not None else torch.stack(cache_t, dim=0)
        if predict_last_n_only:
            output = output[-predict_last_n_only:]
        if keep_all_weights:
            return output, all_weights, cache
        return output, weights, cache

    def routing(self):
        """(layers, T, B, L) routing of the last call, or None."""
        r = [l.last_routing for l in self.decoder_layers]
        return None if any(x is None for x in r) else torch.stack(r, dim=0)


class HierHTADecoder(GlobalHTADecoder):
    def __init__(self, params):
        super().__init__(params)
        enabled = params.get("hier_levels", ["local", "region", "doc"])
        self.levels = [l for l in LEVEL_ORDER if l in enabled]
        assert "region" in self.levels, "the region (flat) memory is always kept"
        self.att_decoder = HierAttDecoder(params, self.levels)
        self.att_decoder._memories_fn = self.memories      # plain attribute, not a sub-module
        self.doc_pool = params.get("hier_doc_pool", 4)
        if "local" in self.levels:
            self.local_proj = Conv2d(params.get("hier_local_channels", 128), self.enc_dim, kernel_size=1)
            zeros_(self.local_proj.weight)
            zeros_(self.local_proj.bias)
        if params.get("hier_fusion", "gate") == "concat":
            self.level_emb = Parameter(torch.zeros(len(self.levels), self.enc_dim))
        self._extra = None

    def set_memories(self, region_raw, taps, reduced_size):
        """Build the non-region memories for the current batch. region_raw: the encoder output
        (B, C, H, W) BEFORE the position code; taps: HierFCNEncoder.taps."""
        extra = {}
        device = region_raw.device
        if "local" in self.levels:
            m = build_local(region_raw, taps["local"], self.local_proj)
            valid = [(min(2 * int(h), m.size(2)), int(w)) for h, w in reduced_size]
            extra["local"] = (flatten_mem(m), level_mask(valid, m.shape[2:], device))
        if "doc" in self.levels:
            m = build_doc(region_raw, self.doc_pool)
            k = self.doc_pool
            valid = [(-(-int(h) // k), -(-int(w) // k)) for h, w in reduced_size]
            extra["doc"] = (flatten_mem(m), level_mask(valid, m.shape[2:], device))
        self._extra = extra

    def memories(self, region_mem, region_mask):
        out = []
        for name in self.levels:
            if name == "region":
                out.append(("region", region_mem, region_mask))
            else:
                if self._extra is None or name not in self._extra:
                    raise RuntimeError("set_memories() must be called before decoding (level %s)" % name)
                mem, mask = self._extra[name]
                out.append((name, mem, mask))
        if hasattr(self, "level_emb"):
            out = [(n, m + self.level_emb[i].to(m.dtype), k) for i, (n, m, k) in enumerate(out)]
        return out
