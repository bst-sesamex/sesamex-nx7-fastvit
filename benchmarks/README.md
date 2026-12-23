简体中文 | [English](./README_en.md)

# benchmarks — 板端 FPS 实测

> FastViT 图像分类在 NX-7100-D032-L 上的板端 FPS 实测。

## 实测 FPS

| 模型 | FPS |
|---|---:|
| `fastvit_t8.apple_in1k` | **3178.05** |
| `fastvit_s12.apple_in1k` | **2375.73** |
| `fastvit_sa12.apple_in1k` | **2041.97** |
| `fastvit_ma36.apple_in1k` | **685.60** |

详细测试条件与逐模型复现命令见 [a2000l/cls.md](./a2000l/cls.md)。

## 复现

```bash
# 主机侧推包
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# 板端全部 4 个规格
bash tools/benchmark_all.sh a2000l 1000
```

> batch 1，板端硬件管线纯推理。环境见 [runtime_envs.md](../runtime_envs.md)。
