"""Coverage-conditioned document completion (new in HAND-Hierarchical; MIT, author's own work).

At each page close (the decoder has just consumed Ⓟ) the head predicts whether the document is
complete. Its input is what is still UNREAD in the visual memory:

  cov_j   = sum over decoded steps of the last-layer cross-attention on memory position j
  r_j     = 1 - min(cov_j, 1)                                   (unread weight of position j)
  u       = sum_j r_j m_j / sum_j r_j                            (unread memory summary, d = 256)
  stats   = [mean_j r_j, fraction of columns whose max coverage < 0.05,
             rightmost covered column / width, unread mass right of it / total unread mass]
  p_complete = sigmoid(MLP([u ; stats (; h_t)]))

`use_state` adds the decoder state h_t (the C2-full variant). The base model is frozen; the head
only replaces the decision taken right after Ⓟ (continue with ⓟ, or stop).
"""
import torch
from torch import nn


def coverage_features(cov, mem, hw):
    """cov (S,), mem (S, C) raw memory, hw = (H, W) grid -> (C + 4,) feature vector."""
    h, w = hw
    r = 1.0 - cov.clamp(max=1.0)
    u = (r.unsqueeze(1) * mem).sum(0) / r.sum().clamp(min=1e-6)
    cov2 = cov.view(h, w)
    col_max = cov2.max(dim=0).values                                   # (W,)
    covered = (col_max >= 0.05).nonzero()
    right = (covered.max().float() + 1) / w if covered.numel() else torch.zeros((), device=cov.device)
    r2 = r.view(h, w)
    k = int(round(float(right) * w))
    right_mass = r2[:, k:].sum() / r2.sum().clamp(min=1e-6)
    stats = torch.stack([r.mean(), (col_max < 0.05).float().mean(), right.float(), right_mass])
    return torch.cat([u, stats])


class CompletionHead(nn.Module):
    def __init__(self, d=256, use_state=False, hidden=128, inputs="all"):
        super().__init__()
        self.use_state = use_state
        # ablation: "all" = [u ; stats], "u" = unread summary only, "stats" = 4 coverage statistics only
        self.inputs = inputs
        self.d = d
        n_cov = {"all": d + 4, "u": d, "stats": 4}[inputs]
        n_in = n_cov + (d if use_state else 0)
        self.norm = nn.LayerNorm(n_in)
        self.mlp = nn.Sequential(nn.Linear(n_in, hidden), nn.ReLU(), nn.Dropout(0.1), nn.Linear(hidden, 1))

    def forward(self, cov_feat, state=None):
        if self.inputs == "u":
            cov_feat = cov_feat[..., :self.d]
        elif self.inputs == "stats":
            cov_feat = cov_feat[..., self.d:]
        x = torch.cat([cov_feat, state], dim=-1) if self.use_state else cov_feat
        return self.mlp(self.norm(x)).squeeze(-1)
