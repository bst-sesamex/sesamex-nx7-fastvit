#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export FastViT timm checkpoints (.safetensors) to ONNX (1000-class logits).

Loads with timm.create_model + the safetensors state dict, exports the full
classification graph (input 256x256 native, opset 17). Softmax / Top-K run
on the deployment CPU.

Usage:
    python export_onnx_fastvit.py                      # every variant below
    python export_onnx_fastvit.py --only small         # name substring filter
    python export_onnx_fastvit.py --weights assets/pt --out-dir assets/onnx

Environment: timm, safetensors, torch, onnx (timm >= 1.0).
"""
import argparse
import os

import torch

# timm model name = safetensors file name (without extension)
VARIANTS = [
    "fastvit_t8.apple_in1k",
    "fastvit_s12.apple_in1k",
    "fastvit_sa12.apple_in1k",
    "fastvit_ma36.apple_in1k",
]


def _reparameterize(m):
    """Structural re-parameterization before export.

    FastViT's RepMixer / MobileOne branches and the ConvNormAct wrappers carry
    batch-norm statistics that the compiler's FP16 conversion does not handle
    (outputs saturate around -9e3). Folding everything into plain convs keeps
    FP32 outputs bit-comparable and makes the graph compile correctly.
    """
    import torch.nn as nn
    n = 0
    for mod in m.modules():
        if hasattr(mod, "reparameterize") and getattr(mod, "reparam_conv", None) is None:
            mod.reparameterize()
            n += 1
    for mod in m.modules():
        if type(mod).__name__ == "ConvNormAct" and isinstance(mod.conv, nn.Conv2d):
            conv, bn = mod.conv, mod.bn
            w = conv.weight.data
            b = conv.bias.data if conv.bias is not None else torch.zeros(w.size(0))
            s = bn.weight.data / torch.sqrt(bn.running_var + bn.eps)
            sh = bn.bias.data - bn.running_mean * s
            conv.weight.data = w * s.reshape(-1, 1, 1, 1)
            conv.bias = nn.Parameter(b + sh)
            bn.weight.data.fill_(1.0)
            bn.bias.data.fill_(0.0)
            bn.running_mean.data.zero_()
            bn.running_var.data.fill_(1.0)
    print(f"  reparameterized {n} blocks, folded {n} ConvNormAct BNs")


def export_one(key, weights_dir, out_dir):
    import timm
    from safetensors.torch import load_file

    path = os.path.join(weights_dir, key + ".safetensors")
    sd = load_file(path)
    m = timm.create_model(key, pretrained=False)
    try:
        m.load_state_dict(sd, strict=True)
    except RuntimeError:
        # some releases prefix keys with "timm."
        clean = {k.replace("timm.", "").replace("_model.", ""): v
                 for k, v in sd.items()}
        m.load_state_dict(clean, strict=True)
    m.eval()
    _reparameterize(m)

    h = m.default_cfg["input_size"][1]
    x = torch.randn(1, 3, h, h)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, key + ".onnx")
    torch.onnx.export(
        m, x, out,
        opset_version=17,
        input_names=["input"], output_names=["output"],
        do_constant_folding=True,
        dynamic_axes=None,
    )
    print("exported", out)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", default="", help="substring filter on variant name")
    ap.add_argument("--weights", default=os.path.join(here, "assets", "pt"))
    ap.add_argument("--out-dir", default=os.path.join(here, "assets", "onnx"))
    args = ap.parse_args()

    for key in VARIANTS:
        if args.only and args.only not in key:
            continue
        export_one(key, args.weights, args.out_dir)


if __name__ == "__main__":
    main()
