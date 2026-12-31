"""Multi-level taps on the inherited FCN encoder (no new parameters).

FCN_Encoder (DAN, CeCILL-C) downsamples by 1, 2, 4, 8, (16, 8), (32, 8) in its six ConvBlocks and
keeps (H/32, W/8) through the four DSC blocks. The final map is the "region" memory of the flat
model. This subclass additionally exposes the output of an intermediate ConvBlock (default: block
4, 128 channels at H/16 x W/8) so the decoder can build a finer "local" memory from it. The
forward output is unchanged, so every flat code path keeps working.
"""
from hand.models.baseline.fcn_encoder import FCN_Encoder


class HierFCNEncoder(FCN_Encoder):
    def __init__(self, params):
        super().__init__(params)
        self.local_tap = params.get("hier_local_tap", 4)
        self.taps = {}

    def forward(self, x):
        taps = {}
        for i, b in enumerate(self.init_blocks):
            x = b(x)
            if i == self.local_tap:
                taps["local"] = x
        for b in self.blocks:
            xt = b(x)
            x = x + xt if x.size() == xt.size() else xt
        self.taps = taps
        return x
