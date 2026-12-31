"""CPU smoke/unit tests for the hierarchical memory (no dataset needed except where skipped)."""
import os
import sys
import argparse

import pytest
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from hand.models.baseline.attention import PositionalEncoding2D  # noqa: E402
from hand.models.baseline.dan_decoder import GlobalHTADecoder  # noqa: E402
from hand.models.baseline.fcn_encoder import FCN_Encoder  # noqa: E402
from hand.models.hierarchical import HierFCNEncoder, HierHTADecoder  # noqa: E402
from hand.models.hierarchical.memories import pe2d_at  # noqa: E402

E14 = os.path.join(ROOT, "weights", "e14_page_best_3580.pt")


def mparams(**kw):
    p = {"input_channels": 3, "dropout": 0.5, "enc_dim": 256, "pe_h_max": 500, "pe_w_max": 1000,
         "l_max": 15000, "dec_num_layers": 8, "dec_num_heads": 4, "dec_res_dropout": 0.1,
         "dec_pred_dropout": 0.1, "dec_att_dropout": 0.1, "dec_dim_feedforward": 256,
         "attention_win": 100, "use_line_indices": False, "two_step_pos_enc_mode": "cat",
         "vocab_size": 99, "additional_tokens": 1, "device": "cpu",
         "hier_levels": ["local", "region", "doc"], "hier_fusion": "gate", "hier_region_bias": 3.0,
         "hier_doc_pool": 4}
    p.update(kw)
    return p


def test_pe_matches_inherited_at_integer_coords():
    ref = PositionalEncoding2D(256, 20, 30, "cpu").pe[:, :, :20, :30]
    ours = pe2d_at(torch.arange(20).float(), torch.arange(30).float(), 256)
    assert torch.allclose(ref, ours, atol=1e-6)


def run(enc, dec, x, tokens):
    feats = enc(x)
    b, c, h, w = feats.shape
    reduced = [[h, w]] * b
    if hasattr(dec, "set_memories"):
        dec.set_memories(feats, enc.taps, reduced)
    pf = dec.features_updater.get_pos_features(feats)
    pf = torch.flatten(pf, 2, 3).permute(2, 0, 1)
    return dec(pf, pf, tokens, reduced, [tokens.size(1)] * b, feats.size(), start=0,
               keep_all_weights=True, padding_value=100)


@pytest.mark.parametrize("fusion", ["gate", "concat"])
@pytest.mark.parametrize("levels", [["local", "region", "doc"], ["region", "doc"], ["local", "region"]])
def test_forward_backward_shapes(fusion, levels):
    torch.manual_seed(0)
    p = mparams(hier_fusion=fusion, hier_levels=levels)
    enc, dec = HierFCNEncoder(p), HierHTADecoder(p)
    x = torch.randn(1, 3, 256, 384)
    tokens = torch.randint(0, 99, (1, 12))
    out, pred, cache, w = run(enc, dec, x, tokens)
    assert pred.shape == (1, 100, 12)
    assert enc.taps["local"].shape[1:] == (128, 16, 48)
    pred.sum().backward()
    # every new parameter receives a gradient path (gate weights start at zero but have grads)
    for n, prm in list(dec.named_parameters()):
        if any(k in n for k in ("att_gate", "local_proj", "level_emb")):
            assert prm.grad is not None, n


def test_gate_normalised_and_recorded():
    p = mparams()
    enc, dec = HierFCNEncoder(p), HierHTADecoder(p)
    enc.eval(); dec.eval()
    dec.att_decoder.record_routing = True
    run(enc, dec, torch.randn(1, 3, 128, 256), torch.randint(0, 99, (1, 7)))
    r = dec.att_decoder.routing()
    assert r.shape == (8, 7, 1, 3)
    assert torch.allclose(r.sum(-1), torch.ones_like(r.sum(-1)), atol=1e-5)
    # initial routing: constant, region ~ e^3/(e^3+2)
    assert abs(float(r[..., 1].mean()) - torch.exp(torch.tensor(3.)) / (torch.exp(torch.tensor(3.)) + 2)) < 1e-4


def test_padding_masks_doc_and_local():
    p = mparams()
    dec = HierHTADecoder(p)
    region = torch.randn(2, 256, 6, 10)
    tap = torch.randn(2, 128, 12, 10)
    enc_taps = {"local": tap}
    dec.set_memories(region, enc_taps, [[6, 10], [3, 5]])
    lm, lmask = dec._extra["local"]
    dm, dmask = dec._extra["doc"]
    assert lm.shape[0] == 12 * 10 and dm.shape[0] == 2 * 3
    assert not lmask[0].any() and lmask[1].sum() == 12 * 10 - 6 * 5
    assert not dmask[0].any() and dmask[1].sum() == 6 - 1 * 2


@pytest.mark.skipif(not os.path.exists(E14), reason="e14 checkpoint not present")
def test_e14_loads_and_starts_near_flat():
    ck = torch.load(E14, map_location="cpu", weights_only=False)
    p = mparams()
    enc_f, dec_f = FCN_Encoder(p), GlobalHTADecoder(p)
    enc_f.load_state_dict(ck["encoder_state_dict"]); dec_f.load_state_dict(ck["decoder_state_dict"])
    enc_h, dec_h = HierFCNEncoder(p), HierHTADecoder(p)
    enc_h.load_state_dict(ck["encoder_state_dict"])
    res = dec_h.load_state_dict(ck["decoder_state_dict"], strict=False)
    assert not res.unexpected_keys
    assert all(("att_gate" in k) or ("local_proj" in k) for k in res.missing_keys), res.missing_keys
    for m in (enc_f, dec_f, enc_h, dec_h):
        m.eval()
    torch.manual_seed(0)
    x = torch.randn(1, 3, 320, 512)
    tokens = torch.randint(0, 99, (1, 20))
    with torch.no_grad():
        _, pf, _, _ = run(enc_f, dec_f, x, tokens)
        _, ph, _, _ = run(enc_h, dec_h, x, tokens)
    agree = (pf.argmax(1) == ph.argmax(1)).float().mean()
    assert agree > 0.6, float(agree)
    # with the gate fully on the region level the hierarchical model IS the flat model
    for l in dec_h.att_decoder.decoder_layers:
        l.att_gate.bias.data[:] = torch.tensor([-1e4, 0., -1e4])
    with torch.no_grad():
        _, ph2, _, _ = run(enc_h, dec_h, x, tokens)
    assert torch.allclose(pf, ph2, atol=1e-4)


def test_mem_cache_greedy_identical():
    torch.manual_seed(1)
    p = mparams()
    enc, dec = HierFCNEncoder(p), HierHTADecoder(p)
    for l in dec.att_decoder.decoder_layers:
        torch.nn.init.normal_(l.att_gate.weight, std=0.1)
    enc.eval(); dec.eval()
    x = torch.randn(1, 3, 128, 256)

    def greedy(use_cache):
        dec.reset_mem_kv_cache()
        feats = enc(x)
        reduced = [list(feats.shape[2:])]
        dec.set_memories(feats, enc.taps, reduced)
        pf = torch.flatten(dec.features_updater.get_pos_features(feats), 2, 3).permute(2, 0, 1)
        seq, cache = [99], None
        for _ in range(15):
            toks = torch.tensor([seq])
            _, pred, cache, _ = dec(pf, pf, toks, reduced, torch.tensor([len(seq)]), feats.size(), start=0,
                                    cache=cache, num_pred=1, padding_value=100, use_mem_cache=use_cache)
            seq.append(int(pred[0, :, -1].argmax()))
        return seq
    with torch.no_grad():
        assert greedy(False) == greedy(True)


def test_sdpa_training_path_matches_explicit():
    torch.manual_seed(2)
    p = mparams(dec_att_dropout=0.0, dec_res_dropout=0.0, dec_pred_dropout=0.0, dropout=0.0)
    enc, dec = HierFCNEncoder(p), HierHTADecoder(p)
    for l in dec.att_decoder.decoder_layers:
        torch.nn.init.normal_(l.att_gate.weight, std=0.1)
    enc.eval()
    x = torch.randn(1, 3, 128, 256)
    tokens = torch.randint(0, 99, (1, 9))
    dec.eval()
    with torch.no_grad():
        _, p_eval, _, _ = run(enc, dec, x, tokens)
    dec.train()
    with torch.no_grad():
        _, p_train, _, _ = run(enc, dec, x, tokens)
    assert torch.allclose(p_eval, p_train, atol=1e-4)
