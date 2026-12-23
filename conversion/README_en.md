English | [简体中文](./README.md)

# conversion — model compilation

> timm safetensors → ONNX → BSTNNX FP16 via the docker toolchain, target chip **NX-7100-D032-L**.

```
.safetensors --export_onnx_fastvit.py--> .onnx --compile.sh (docker bst_run)--> model/a2000l/<variant>/
```

| file | description |
|---|---|
| `export_onnx_fastvit.py` | timm weight export, opset 17, NCHW, logits output |
| `assets/pt/`, `assets/onnx/` | upstream safetensors and exported ONNX, committed in-repo |
| `assets/MANIFEST.txt` | size + SHA256 of every asset; check with `tools/verify_assets.py` |
| `compile.sh [variant] [onnx_dir]` | batch compile, docker image `bst_ai_tools:2.2.0-a2000l` |

## Usage

```bash
# 1. verify in-repo assets
bash ../tools/download_assets.sh

# 2. compile
bash compile.sh                      # all 4 variants
bash compile.sh fastvit_t8.apple_in1k              # a single variant

# 3. verify outputs (after copying into model/a2000l/)
python3 ../tools/verify_models.py
```

Compile flags:

```bash
bst_run -m=<variant>.onnx -it=f16 -t=A2000L -sr -ss --no-color
```

- `-it=f16`: FP16 compilation, no quantization/calibration needed
- `-sr -ss`: compile only, no Golden, no simulation
- output is 5 files per model: metadata, weight_0, weight_1, low_level_dag_0, rvv_lib

## Preprocessing

Classification preprocessing (matches training): short-side resize to round(size·256/224)
→ center crop size×size → /255 → mean/std normalization
(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225)). mean/std run on the **runtime side**
(the compiled package takes /255-only float16 input); see
[../runtime/python/pybsnn_demo.py](../runtime/python/pybsnn_demo.py) and
[../runtime/cpp/src/image_process.cpp](../runtime/cpp/src/image_process.cpp).

## Notes

- all variants use 256×256 input
- whole-model conversion and compilation, no model splitting
