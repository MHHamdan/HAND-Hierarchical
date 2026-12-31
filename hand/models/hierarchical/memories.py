"""Construction of the local / region / document visual memories.

All three memories live in the same 256-d space and carry a 2D sinusoidal position code
evaluated at the CENTRE of each cell expressed in region-grid units, so one image location has
the same code at every level. At integer region coordinates the code is bit-identical to the
inherited PositionalEncoding2D (checked in tests/test_hierarchical.py), which is what lets the
pretrained cross-attention read the new memories at initialisation.

  region : the flat model's memory, F (B, C, H/32, W/8) + PE at (i, j)
  local  : up2_rows(F) + P(T4), T4 the (H/16, W/8, 128) encoder tap, P a zero-initialised 1x1
           projection, PE at (i/2 - 1/4, j). At initialisation local == region repeated twice in
           height; the projection lets finer vertical detail in.
  doc    : avgpool_{k x k}(F), PE at (k i + (k-1)/2, k j + (k-1)/2); k = 4 by default, i.e. 1/16
           of the region positions.
"""
import math

import torch
import torch.nn.functional as Fn


def pe2d_at(h_coords, w_coords, dim):
    """(1, dim, len(h), len(w)) sinusoidal code at real-valued coordinates, same formula as
    hand.models.baseline.attention.PositionalEncoding2D."""
    device = h_coords.device
    div = torch.exp(-torch.arange(0., dim // 2, 2, device=device) / dim * math.log(10000.0)).unsqueeze(1)
    hh, ww = len(h_coords), len(w_coords)
    pe = torch.zeros((1, dim, hh, ww), device=device)
    h = h_coords.float().unsqueeze(0)
    w = w_coords.float().unsqueeze(0)
    pe[:, :dim // 2:2] = torch.sin(h * div).unsqueeze(0).unsqueeze(3).expand(1, -1, hh, ww)
    pe[:, 1:dim // 2:2] = torch.cos(h * div).unsqueeze(0).unsqueeze(3).expand(1, -1, hh, ww)
    pe[:, dim // 2::2] = torch.sin(w * div).unsqueeze(0).unsqueeze(2).expand(1, -1, hh, ww)
    pe[:, dim // 2 + 1::2] = torch.cos(w * div).unsqueeze(0).unsqueeze(2).expand(1, -1, hh, ww)
    return pe


def flatten_mem(x):
    """(B, C, H, W) -> (H*W, B, C), the memory layout of the decoder."""
    return torch.flatten(x, start_dim=2, end_dim=3).permute(2, 0, 1)


def level_mask(valid_hw, grid_hw, device):
    """Key-padding mask (B, H*W): True outside each sample's valid (h, w)."""
    b = len(valid_hw)
    h_max, w_max = grid_hw
    mask = torch.ones((b, h_max, w_max), dtype=torch.bool, device=device)
    for i, (h, w) in enumerate(valid_hw):
        mask[i, :h, :w] = False
    return torch.flatten(mask, start_dim=1)


def build_local(region, tap, proj, cache=None):
    """region (B, C, H, W), tap (B, C', 2H', W) -> local memory (B, C, H_l, W)."""
    b, c, h, w = region.shape
    h_l = tap.size(2)
    up = region.repeat_interleave(2, dim=2)[:, :, :h_l]
    if up.size(2) < h_l:  # odd heights: replicate the last row
        up = torch.cat([up, up[:, :, -1:].expand(-1, -1, h_l - up.size(2), -1)], dim=2)
    feats = up + proj(tap)[:, :, :, :w]
    hc = torch.arange(h_l, device=region.device).float() / 2 - 0.25
    wc = torch.arange(w, device=region.device).float()
    return feats + pe2d_at(hc, wc, c).to(feats.dtype)


def build_doc(region, k):
    b, c, h, w = region.shape
    pooled = Fn.avg_pool2d(region, kernel_size=k, stride=k, ceil_mode=True)
    hd, wd = pooled.shape[2:]
    hc = torch.arange(hd, device=region.device).float() * k + (k - 1) / 2
    wc = torch.arange(wd, device=region.device).float() * k + (k - 1) / 2
    return pooled + pe2d_at(hc, wc, c).to(pooled.dtype)
