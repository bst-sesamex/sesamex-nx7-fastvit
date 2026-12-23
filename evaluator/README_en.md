English | [简体中文](./README.md)

# evaluator — accuracy validation

> Per-tensor comparison of board packages vs upstream ONNX; metrics are MAE and cosine similarity.

## Standard

100 random images sampled from the ImageNet validation set; board packages are compared
tensor-by-tensor against the upstream ONNX FP32 reference (single output `[1,1000]`).

`MAE = (1/N) Σ |xᵢ − yᵢ|`

`cosine = x·y / (‖x‖₂ · ‖y‖₂)`

> Per-tensor cosine similarity ≥ 0.99 → PASS; a model takes its worst tensor; zero-norm tensors
> are undefined and not counted.

## Usage

Two scripts: `eval_collect_board.py` runs the compiled package **on the board** and saves raw
outputs; `eval_validate.py` runs the ONNX reference **on PC** and scores.

```bash
# 1. board: run the package over 100 ImageNet images, save raw outputs
python3 eval_collect_board.py     --model ../model/a2000l/fastvit_t8.apple_in1k --task cls224     --images /data/imagenet/val --limit 100 --seed 0     --save-out raw_fastvit_t8.apple_in1k.npz

# 2. PC: same images through the upstream ONNX FP32 reference
python3 eval_validate.py --backend onnx     --model ../conversion/assets/onnx/fastvit_t8.apple_in1k.onnx --task cls224     --images /path/to/imagenet/val --limit 100 --seed 0     --save-out raw_onnx.npz

# 3. score (on PC)
python3 eval_validate.py --compare raw_onnx.npz raw_fastvit_t8.apple_in1k.npz
```

> The image set is decided by directory + `--seed` (default 0); use the same `--images` and
> `--seed` on both backends so the image sets match.
> cls preprocessing: short-side resize round(size·256/224) + center crop + /255 + mean/std
> (mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)); identical on both sides.
