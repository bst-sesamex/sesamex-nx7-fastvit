简体中文 | [English](./README_en.md)

# tools — 辅助脚本

| 脚本 | 用途 |
|---|---|
| `verify_models.py` | 校验每个编译包的文件集与 SHA256，对照 `manifest.yaml` |
| `verify_assets.py` | 校验 `conversion/assets/` 内 safetensors 与 onnx 的 SHA256，对照 `MANIFEST.txt` |
| `download_assets.sh` | 资产校验的快捷入口 |
| `deploy_to_board.sh <ip> <pwd> [chip]` | 通过 ssh 推包到板端并本地编译 |
| `benchmark_all.sh [chip] [loops]` | 板端对全部包跑 `bsnn-sampbench` |

典型流程：

```bash
python3 verify_models.py                        # 编译包完整性
bash download_assets.sh                         # 资产完整性，主机执行
bash deploy_to_board.sh <ip> <pwd>              # 上板
# 板端执行：
bash benchmark_all.sh a2000l 1000
```
