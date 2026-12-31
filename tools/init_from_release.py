#!/usr/bin/env python3
"""Build the --init-from checkpoint for mixed-page training from the public page model.

The mixed-page models were initialised from the Faster-HAND page model (training checkpoint
best_3580.pt, sha256 d94af141...). Its weights are public as the release
`MHamdan/hand-read2016-page` (Hugging Face) / `hand-read2016-page` (GitHub release v1.1.0 of
MHHamdan/Faster-HAND). This script converts that release into the dict the trainer loads
(`encoder_state_dict`, `decoder_state_dict`, `charset`). The tensors are the training
checkpoint's own fp32 weights, so initialisation is identical; optimiser state is not part of
the release and is not needed (the trainer resets it on transfer).

  python tools/init_from_release.py --out weights/e14_page_best_3580.pt
  python tools/init_from_release.py --release /path/to/hand-read2016-page --out weights/e14_page_best_3580.pt
"""
import argparse
import json
import os

import torch
from safetensors.torch import load_file


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", default="MHamdan/hand-read2016-page",
                    help="local release directory or Hugging Face repo id")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    path = a.release
    if not os.path.isdir(path):
        from huggingface_hub import snapshot_download
        path = snapshot_download(repo_id=path, allow_patterns=["model.safetensors", "charset.json", "config.json"])
    sd = load_file(os.path.join(path, "model.safetensors"))
    enc = {k[len("encoder."):]: v for k, v in sd.items() if k.startswith("encoder.")}
    dec = {k[len("decoder."):]: v for k, v in sd.items() if k.startswith("decoder.")}
    if len(enc) + len(dec) != len(sd):
        raise SystemExit("unexpected tensor names in %s" % path)
    charset = json.load(open(os.path.join(path, "charset.json"), encoding="utf-8"))["charset"]
    n = sum(v.numel() for v in enc.values()) + sum(v.numel() for v in dec.values())
    if n != 7033700:
        raise SystemExit("expected the 7,033,700-parameter page model, got %d parameters" % n)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    torch.save({"encoder_state_dict": enc, "decoder_state_dict": dec, "charset": charset,
                "source": "Faster-HAND release hand-read2016-page"}, a.out)
    print("wrote %s (%d parameters, charset %d)" % (a.out, n, len(charset)))


if __name__ == "__main__":
    main()
