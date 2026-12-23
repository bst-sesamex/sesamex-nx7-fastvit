English | [简体中文](./README.md)

# sesamex-nx7-fastvit

FastViT image classification on BST **NX-7100-D032-L** — 4 BSTNNX FP16 compiled packages, verified on the board (C++ and Python demos).

- **Task**: single-label image classification, ImageNet-1k 1000 classes, top-5 probabilities; also widely used as a backbone for downstream tasks.
- **Upstream**: timm (FastViT weights under Apple license, code Apache-2.0)
- **Toolchain**: `bst_ai_tools:2.2.0-a2000l` (bst_run 2.2.0, compile-only `-sr -ss`)
- **Board runtime**: libbsnnrt v1.5.7 (BSNN 0.13 API), OpenCV 4.6, Ubuntu 24.04 aarch64

> FastViT (Apple, ICML 2023): MA-RepViT hybrid of re-parameterizable RepLK/RepConv large kernels and linear self-attention; structurally re-parameterized after training for low inference latency. All 4 variants here are 256×256.

## 1. Model and parameters

| Item | Value |
|---|---|
| Input | 256×256 RGB (short-side resize to round(256·256/224)=292 + center crop 256) |
| Normalization | /255 then mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225) |
| Output | `[1,1000]` logits; softmax / top-5 on CPU |
| Classes | 1000 (ImageNet-1k) |
| Precision | FP16 |
| batch | 1 |

## 2. Supported models and board FPS

> Test conditions: NX-7100-D032-L, pure inference, batch 1; `bsnn-sampbench -l 1000 -p 4`.

| Model | Params | FPS |
|---|---:|---:|
| `fastvit_t8.apple_in1k` | 4.03M | 3178.05 |
| `fastvit_s12.apple_in1k` | 9.47M | 2375.73 |
| `fastvit_sa12.apple_in1k` | 11.58M | 2041.97 |
| `fastvit_ma36.apple_in1k` | 44.07M | 685.60 |

> Board-side hardware-pipeline pure inference; see [runtime_envs.md](./runtime_envs.md) for the test environment.
> Package SHA256 listed in [manifest.yaml](./manifest.yaml); re-check with `python3 tools/verify_models.py`.

## 3. Directory layout

```
├── README.md / README_cn.md / README_en.md   this file (Chinese / Chinese / English)
├── use.md                       directory overview
├── runtime_envs.md              board / toolchain version log
├── LICENSE                      Apache-2.0 (code and weights)
├── manifest.yaml                BSTNNX version + per-package SHA256 + FPS + validation index
├── conversion/                  timm weights → onnx export, batch compile script, upstream assets
├── model/a2000l/                4 compiled packages (5 files each)
├── runtime/cpp/                 C++ board demo (CMake)
├── runtime/python/              Python board demo (ctypes on libbsnnrt)
├── evaluator/                   MAE + cosine similarity validation, 100 random images
├── benchmarks/                  board FPS measurements and reproduction
├── test_data/                   test images
└── tools/                       verify / download-assets / deploy / benchmark scripts
```

Each package has exactly 5 files: `metadata.bin` / `weight_0.bin` / `weight_1.bin` / `low_level_dag_0.bin` / `rvv_lib.bin`.

## 4. Model conversion

> timm weights (safetensors) → ONNX; runs on an x86 host.

```bash
pip3 install timm torch onnx safetensors

cd conversion
python3 export_onnx_fastvit.py --weights-dir assets/pt --out-dir assets/onnx
# output: conversion/assets/onnx/fastvit_{t8,s12,sa12,ma36.apple_in1k}.onnx (opset 17, NCHW)
```

> The export loads safetensors with `timm.create_model(..., pretrained=False)` + `load_state_dict`;
> input name `input`, output name `output` (logits; softmax is not in the graph).

Upstream safetensors/`.onnx` files **are stored in the repo** ([conversion/assets/pt](./conversion/assets/pt) and
[conversion/assets/onnx](./conversion/assets/onnx)); SHA256 list in
[conversion/assets/MANIFEST.txt](./conversion/assets/MANIFEST.txt), check with
`bash tools/download_assets.sh` or `python3 tools/verify_assets.py`.

## 5. Model compilation

> ONNX → BSTNNX FP16 via the docker toolchain on an x86 host.

```bash
cd conversion
bash compile.sh                 # all 4 variants → conversion/output/A2000L/
bash compile.sh fastvit_t8.apple_in1k        # a single variant
# then copy output/A2000L/<variant> into model/a2000l/ and verify:
python3 tools/verify_models.py
```

Compile flags (all via `bst_run` command line; no yaml compile config on A2000):
`bst_run -m=<onnx> -it=f16 -t=A2000L -sr -ss --no-color` (256×256 RGB, f16; the 2.2.0-a2000l image is compile-only, board=False in the chip registry — functional checks use the §6 demos).

## 6. Board test

> Board environment: NX-7100-D032-L, Ubuntu 24.04 aarch64.

### 6.1 C++ demo

> Prerequisites on a fresh board: libbsnnrt (v1.5.7, `/usr/lib/libbsnnrt.so` + `/usr/include/bsnn/bsnn.h`) and OpenCV 4.x (auto-detected by cmake); both ship with the NX-7100-D032-L image.

```bash
# deploy (host side, board IP/password as arguments)
bash tools/deploy_to_board.sh <board-ip> <root-password> a2000l

# build on the board (cmake + g++, OpenCV 4.x, libbsnnrt 0.13 API)
cd runtime/cpp && bash build.sh

# run (top-5 on test_data/sample.jpg)
bash run_demo.sh            # equivalent to the line below
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k
```

### 6.2 Python demo

> ctypes on libbsnnrt directly; self-contained, no pybsnn wheel needed.

```bash
cd runtime/python
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet --loop 100   # with FPS
```

### 6.3 Pure-inference FPS

> Board-side bsnn-sampbench tool.

```bash
/userdata/bsnn/app/bsnn-sampbench -m model/a2000l/fastvit_t8.apple_in1k/metadata.bin -l 1000 -p 4
# or all 4 variants in one go:
bash tools/benchmark_all.sh a2000l 1000
```

## 7. Visual examples

Input `test_data/sample.jpg`, model `fastvit_t8.apple_in1k`, measured on NX-7100-D032-L (top-1 goldfish 0.8463, C++/Python identical; top-5 overlay in the top-right corner):

| | File |
|---|---|
| C++ demo output (top-5 overlay) | [test_data/fastvit_t8_cpp_a2000l.jpg](./test_data/fastvit_t8_cpp_a2000l.jpg) |
| Python demo output (top-5 overlay) | [test_data/fastvit_t8_py_a2000l.jpg](./test_data/fastvit_t8_py_a2000l.jpg) |

The terminal prints top-5 as well; reference output: [test_data/fastvit_t8_py_a2000l.txt](./test_data/fastvit_t8_py_a2000l.txt)

Reproduce (on the board):

```bash
# C++ (top-1 goldfish)
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k -o out.jpg
# output should match test_data/fastvit_t8_cpp_a2000l.jpg

# Python (same top-5 as C++)
cd ../python && python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet -o out.jpg
# output should match test_data/fastvit_t8_py_a2000l.jpg
```

## 8. Validation standard

100 random images from the dataset (ImageNet-1k validation sampling); MAE and cosine similarity.

- Board packages (pybsnn backend) vs upstream ONNX (onnxruntime FP32 reference), per-tensor;
- Metric definitions:

`MAE = (1/N) Σ |xᵢ − yᵢ|`

`cosine = x·y / (‖x‖₂ · ‖y‖₂)`

- Per-tensor cosine similarity ≥ 0.99 → PASS; a model takes its worst tensor; zero-norm tensors are undefined and not counted;
- Reproduce with [evaluator/README.md](./evaluator/README.md) (`evaluator/eval_collect_board.py` on the board + `evaluator/eval_validate.py` on PC for the reference and `--compare` scoring).

Measured results (ImageNet random 100 images, per-tensor, single output `[1,1000]`):

| Model | Tensors passed | Min cosine similarity | Max MAE | Result |
|---|---|---|---|---|
| `fastvit_t8.apple_in1k` | 1/1 | 0.999947 | 0.027121 | PASS |
| `fastvit_s12.apple_in1k` | 1/1 | 0.999978 | 0.019108 | PASS |
| `fastvit_sa12.apple_in1k` | 1/1 | 0.999979 | 0.019052 | PASS |
| `fastvit_ma36.apple_in1k` | 1/1 | 0.999897 | 0.018542 | PASS |

## 9. License

- **Code/config/docs** (runtime, conversion, evaluator, tools): Apache-2.0, see [LICENSE](./LICENSE).
- **Model weights** (model/ packages and upstream safetensors/onnx): FastViT weights published via timm carry the **Apple FastViT LICENSE** (research/non-commercial restricted; confirm terms for commercial use); compiled packages inherit that license.
