[English](./README_en.md) | 简体中文

# conversion — 模型编译

> 流程：timm safetensors 导出 ONNX，再经 docker 工具链编译为 BSTNNX FP16，目标芯片 **NX-7100-D032-L**。

```
.safetensors --export_onnx_fastvit.py--> .onnx --compile.sh (docker bst_run)--> model/a2000l/<variant>/
```

| 文件 | 说明 |
|---|---|
| `export_onnx_fastvit.py` | timm 权重导出，opset 17、NCHW、输出 logits |
| `assets/pt/`、`assets/onnx/` | 上游 safetensors 与导出 ONNX，已随仓库提供 |
| `assets/MANIFEST.txt` | 全部资产的大小与 SHA256 清单，校验用 `tools/verify_assets.py` |
| `compile.sh [variant] [onnx_dir]` | 批量编译，docker 镜像 `bst_ai_tools:2.2.0-a2000l` |

## 使用方法

```bash
# 1. 校验仓内资产完整性
bash ../tools/download_assets.sh

# 2. 编译
bash compile.sh                      # 全部 4 个规格
bash compile.sh fastvit_t8.apple_in1k              # 单个规格

# 3. 校验产物（先拷入 model/a2000l/）
python3 ../tools/verify_models.py
```

编译参数：

```bash
bst_run -m=<variant>.onnx -it=f16 -t=A2000L -sr -ss --no-color
```

- `-it=f16`：FP16 编译，无需量化或校准
- `-sr -ss`：只编译，不生成 Golden、不仿真
- 产物为每模型 5 个文件：metadata、weight_0、weight_1、low_level_dag_0、rvv_lib

## 预处理说明

分类预处理（与训练一致）：resize 短边到 round(size·256/224) → 中心裁剪 size×size
→ /255 → mean/std 归一化（mean=(0.485, 0.456, 0.406)，std=(0.229, 0.224, 0.225)）。mean/std 在 **runtime 侧**完成
（编译包输入是 /255 后未归一化的 float16），实现见
[../runtime/python/pybsnn_demo.py](../runtime/python/pybsnn_demo.py) 与
[../runtime/cpp/src/image_process.cpp](../runtime/cpp/src/image_process.cpp)。

## 说明

- 各变体输入均为 256×256
- 整体转换、整体编译，无模型切分
