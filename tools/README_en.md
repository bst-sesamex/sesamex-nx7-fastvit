简体中文 | [English](./README.md)

# tools — Helper scripts

| script | purpose |
|---|---|
| `verify_models.py` | check each package's file set + SHA256 against `manifest.yaml` |
| `verify_assets.py` | check safetensors/onnx SHA256 under `conversion/assets/` against `MANIFEST.txt` |
| `download_assets.sh` | shortcut for the asset check |
| `deploy_to_board.sh <ip> <pwd> [chip]` | push packages to the board over ssh and build there |
| `benchmark_all.sh [chip] [loops]` | run `bsnn-sampbench` on all packages on the board |

Typical flow:

```bash
python3 verify_models.py                        # package integrity
bash download_assets.sh                         # asset integrity, on the host
bash deploy_to_board.sh <ip> <pwd>              # deploy to board
# on the board:
bash benchmark_all.sh a2000l 1000
```
