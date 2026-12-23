[English](./README_en.md) | 简体中文

# sesamex-nx7-fastvit

FastViT 图像分类 在 BST **NX-7100-D032-L** 上的部署包 —— 4 个 BSTNNX FP16 编译包，板端验证通过（C++ 与 Python demo）。

- **用途**：单标签图像分类，输出 ImageNet-1k 1000 类的 top-5 概率，也常作为下游任务的骨干网络。
- **上游**：timm（FastViT 权重 Apple LICENSE，代码 Apache-2.0）
- **工具链**：`bst_ai_tools:2.2.0-a2000l`（bst_run 2.2.0，compile-only `-sr -ss`）
- **板端 runtime**：libbsnnrt v1.5.7（BSNN 0.13 API），OpenCV 4.6，Ubuntu 24.04 aarch64

> FastViT（Apple, ICML 2023）：RepLK/RepConv 重参数化大核与线性自注意力混合的 MA-RepViT 结构，训练后可等价重参数化，推理延迟低。本仓 4 个变体均为 256×256。

## 1. 模型与参数

| 参数 | 值 |
|---|---|
| 输入 | 256×256 RGB（resize 短边 round(256·256/224)=292 + 中心裁剪 256） |
| 归一化 | /255 后 mean=(0.485, 0.456, 0.406)，std=(0.229, 0.224, 0.225) |
| 输出 | `[1,1000]` logits，CPU 侧 softmax 得概率（demo 直接取 top-5） |
| 类别数 | 1000（ImageNet-1k） |
| 精度 | FP16 |
| batch | 1 |

## 2. 支持的模型与板端 FPS

> 测试条件：NX-7100-D032-L，纯推理，batch 1；`bsnn-sampbench -l 1000 -p 4`。

| 模型 | 参数量 | FPS |
|---|---:|---:|
| `fastvit_t8.apple_in1k` | 4.03M | 3178.05 |
| `fastvit_s12.apple_in1k` | 9.47M | 2375.73 |
| `fastvit_sa12.apple_in1k` | 11.58M | 2041.97 |
| `fastvit_ma36.apple_in1k` | 44.07M | 685.60 |

> 板端硬件管线纯推理实测；测试环境见 [runtime_envs.md](./runtime_envs.md)。
> 各包 SHA256 见 [manifest.yaml](./manifest.yaml)，`python3 tools/verify_models.py` 可复验。

## 3. 目录结构

```
├── README.md / README_cn.md / README_en.md   本文件（中文 / 中文 / English）
├── use.md                       目录用途速览
├── runtime_envs.md              板端/工具链版本记录
├── LICENSE                      Apache-2.0（代码与权重）
├── manifest.yaml                BSTNNX 版本 + 各包 SHA256 + FPS + 验证结果索引
├── conversion/                  模型编译：timm 权重→onnx 导出、批量编译脚本、上游资产
├── model/a2000l/                4 个编译产物包（每包 5 文件）
├── runtime/cpp/                 C++ 板端 demo（CMake）
├── runtime/python/              Python 板端 demo（ctypes 直调 libbsnnrt）
├── evaluator/                   验证脚本（MAE + 余弦相似度，100 张随机测试图）
├── benchmarks/                  板端 FPS 实测与复现方法
├── test_data/                   测试图
└── tools/                       校验/资产下载/上板/benchmark 脚本
```

每包固定 5 文件：`metadata.bin` / `weight_0.bin` / `weight_1.bin` / `low_level_dag_0.bin` / `rvv_lib.bin`。

## 4. 模型转换

> 流程：timm 权重（safetensors）导出 ONNX；在 x86 主机上执行。

```bash
pip3 install timm torch onnx safetensors

cd conversion
python3 export_onnx_fastvit.py --weights-dir assets/pt --out-dir assets/onnx
# 产物: conversion/assets/onnx/fastvit_{t8,s12,sa12,ma36.apple_in1k}.onnx（opset 17, NCHW）
```

> 导出用 `timm.create_model(..., pretrained=False)` + `load_state_dict` 加载 safetensors，
> 输入名 `input`、输出名 `output`（logits，softmax 不在图内）。

上游 safetensors/`.onnx` **已随仓库提供**（[conversion/assets/pt](./conversion/assets/pt) 与
[conversion/assets/onnx](./conversion/assets/onnx)），无需外部下载；SHA256 清单见
[conversion/assets/MANIFEST.txt](./conversion/assets/MANIFEST.txt)，
`bash tools/download_assets.sh` 或 `python3 tools/verify_assets.py` 可校验完整性。

## 5. 模型编译

> 流程：ONNX 编译为 BSTNNX FP16；在 x86 主机上通过 docker 工具链执行。

```bash
cd conversion
bash compile.sh                 # 全部 4 个规格 → conversion/output/A2000L/
bash compile.sh fastvit_t8.apple_in1k        # 只编译一个规格
# 编译完成后把 output/A2000L/<variant> 拷入 model/a2000l/，然后校验:
python3 tools/verify_models.py
```

编译参数（全部走 `bst_run` 命令行 flag，A2000 无 yaml 编译配置）：
`bst_run -m=<onnx> -it=f16 -t=A2000L -sr -ss --no-color`（256×256 RGB、f16；2.2.0-a2000l 镜像为 compile-only，芯片注册表 board=False，无板端 stage；功能验证用 §6 的 demo）。

## 6. 板端测试

> 测试环境：NX-7100-D032-L，Ubuntu 24.04 aarch64。

### 6.1 C++ demo

> 新板前置条件：板端已装 libbsnnrt（v1.5.7，`/usr/lib/libbsnnrt.so` + `/usr/include/bsnn/bsnn.h`）与 OpenCV 4.x（cmake 自动探测）；均为 NX-7100-D032-L 出厂镜像自带，无需额外安装。

```bash
# 上板（主机侧，板 IP/密码作参数）
bash tools/deploy_to_board.sh <board-ip> <root-password> a2000l

# 板上编译（cmake + g++，OpenCV 4.x，libbsnnrt 0.13 API）
cd runtime/cpp && bash build.sh

# 运行（对 test_data/sample.jpg 输出 top-5）
bash run_demo.sh            # 等价于下面一行
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k
```

### 6.2 Python demo

> 通过 ctypes 直调 libbsnnrt，自包含，无需 pybsnn wheel。

```bash
cd runtime/python
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet --loop 100   # 附 FPS
```

### 6.3 纯推理 FPS

> 使用板端 bsnn-sampbench 工具。

```bash
/userdata/bsnn/app/bsnn-sampbench -m model/a2000l/fastvit_t8.apple_in1k/metadata.bin -l 1000 -p 4
# 或一键全部 4 个规格:
bash tools/benchmark_all.sh a2000l 1000
```

## 7. 可视化示例

输入 `test_data/sample.jpg`，模型 `fastvit_t8.apple_in1k`，板端 NX-7100-D032-L 实测输出（top-1 goldfish 0.8463，C++/Python 一致；输出图右上角为 top-5 叠印）：

| | 文件 |
|---|---|
| C++ demo 输出（右上角叠印 top-5） | [test_data/fastvit_t8_cpp_a2000l.jpg](./test_data/fastvit_t8_cpp_a2000l.jpg) |
| Python demo 输出（右上角叠印 top-5） | [test_data/fastvit_t8_py_a2000l.jpg](./test_data/fastvit_t8_py_a2000l.jpg) |

终端同时打印 top-5；参考输出：[test_data/fastvit_t8_py_a2000l.txt](./test_data/fastvit_t8_py_a2000l.txt)

复现命令（板上）：

```bash
# C++（top-1 goldfish）
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k -o out.jpg
# 输出应与 test_data/fastvit_t8_cpp_a2000l.jpg 一致

# Python（与 C++ 相同的 top-5）
cd ../python && python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k --norm imagenet -o out.jpg
# 输出应与 test_data/fastvit_t8_py_a2000l.jpg 一致
```

## 8. 验证标准

从所对应的数据集（ImageNet-1k 验证集采样）里面随机挑选的 100 张图片。验证的 MAE 和余弦相似度。

- 板端编译包（pybsnn 后端）与上游 ONNX（onnxruntime FP32 参考）逐张量对比；
- 验证指标定义：

`MAE = (1/N) Σ |xᵢ − yᵢ|`

`cosine = x·y / (‖x‖₂ · ‖y‖₂)`

- 逐张量余弦相似度 ≥ 0.99 判 PASS，模型结果取最差张量；零范数张量无定义，不计 PASS；
- 复现命令见 [evaluator/README.md](./evaluator/README.md)（`evaluator/eval_collect_board.py` 板端采集 + `evaluator/eval_validate.py` PC 参考与 `--compare` 打分）。

实测结果（ImageNet 随机 100 张，逐张量对比，输出 `[1,1000]` 单张量）：

| 模型 | 通过张量 | 最低余弦相似度 | 最大 MAE | 结果 |
|---|---|---|---|---|
| `fastvit_t8.apple_in1k` | 1/1 | 0.999947 | 0.027121 | PASS |
| `fastvit_s12.apple_in1k` | 1/1 | 0.999978 | 0.019108 | PASS |
| `fastvit_sa12.apple_in1k` | 1/1 | 0.999979 | 0.019052 | PASS |
| `fastvit_ma36.apple_in1k` | 1/1 | 0.999897 | 0.018542 | PASS |

## 9. 许可

- **代码/配置/文档**（runtime、conversion、evaluator、tools）：Apache-2.0，见 [LICENSE](./LICENSE)。
- **模型权重**（model/ 编译包及上游 safetensors/onnx）：timm 发布的 FastViT 权重沿用 **Apple FastViT LICENSE**（研究/非商业受限，商用需自行确认条款），编译产物沿用该许可。
