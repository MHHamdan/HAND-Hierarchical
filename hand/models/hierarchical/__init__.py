"""Hierarchical visual memory for HAND (new in HAND-Hierarchical; MIT, author's own work).

The modules here subclass or wrap the DAN-derived baseline classes in hand/models/baseline/
(CeCILL-C, Denis Coquenet; see release/NOTICE.md). Parameter names of every inherited
sub-module are kept, so a flat HAND checkpoint loads strictly into the inherited part and
only the new parameters start from their initialisation.
"""
from hand.models.hierarchical.encoder import HierFCNEncoder
from hand.models.hierarchical.decoder import HierHTADecoder

__all__ = ["HierFCNEncoder", "HierHTADecoder"]
