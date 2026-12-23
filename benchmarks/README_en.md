English | [简体中文](./README.md)

# benchmarks — On-board FPS

> FastViT image classification FPS measured on NX-7100-D032-L.

## Measured FPS

| model | FPS |
|---|---:|
| `fastvit_t8.apple_in1k` | **3178.05** |
| `fastvit_s12.apple_in1k` | **2375.73** |
| `fastvit_sa12.apple_in1k` | **2041.97** |
| `fastvit_ma36.apple_in1k` | **685.60** |

Test conditions and per-model reproduce commands: [a2000l/cls_en.md](./a2000l/cls_en.md).

## Reproduce

```bash
# host side deploy
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# all 4 variants on the board
bash tools/benchmark_all.sh a2000l 1000
```

> batch 1, board hardware pipeline pure inference. Environment: [runtime_envs.md](../runtime_envs.md).
