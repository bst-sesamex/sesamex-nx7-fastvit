[English](./README_en.md) | 简体中文

# evaluator — 精度验证

> 对板端编译包与上游 ONNX 做逐张量对比，指标为 MAE 与余弦相似度。

## 验证标准

从 ImageNet 验证集样本随机挑选 100 张图片，板端编译包与上游 ONNX FP32 参考逐张量对比（输出 `[1,1000]` 单张量）。

`MAE = (1/N) Σ |xᵢ − yᵢ|`

`cosine = x·y / (‖x‖₂ · ‖y‖₂)`

> 逐张量余弦相似度 ≥ 0.99 判 PASS，模型结果取最差张量；零范数张量无定义，不计 PASS。

## 使用方法

两个脚本分工：`eval_collect_board.py` 在**板端**跑编译包存原始输出；`eval_validate.py` 在 **PC** 跑 ONNX 参考并打分。

```bash
# 1. 板端：对 100 张 ImageNet 图跑编译包并保存原始输出
python3 eval_collect_board.py     --model ../model/a2000l/fastvit_t8.apple_in1k --task cls224     --images /data/imagenet/val --limit 100 --seed 0     --save-out raw_fastvit_t8.apple_in1k.npz

# 2. PC：同批图片走上游 ONNX FP32 参考
python3 eval_validate.py --backend onnx     --model ../conversion/assets/onnx/fastvit_t8.apple_in1k.onnx --task cls224     --images /path/to/imagenet/val --limit 100 --seed 0     --save-out raw_onnx.npz

# 3. 打分（PC 上）
python3 eval_validate.py --compare raw_onnx.npz raw_fastvit_t8.apple_in1k.npz
```

> 图片选取由目录与 `--seed` 决定，默认 0；两个后端用相同 `--images` 和 `--seed` 保证图片集一致。
> cls 预处理：resize 短边 round(size·256/224) + 中心裁剪 + /255 + mean/std（mean=(0.485, 0.456, 0.406)，std=(0.229, 0.224, 0.225)）；两侧一致。
