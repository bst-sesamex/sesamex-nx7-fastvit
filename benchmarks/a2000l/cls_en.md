
English | [简体中文](./cls.md)

# Benchmark — FastViT image classification

| item | value |
|---|---|
| task | image classification, 4 variants (see FPS table) |
| chip | NX-7100-D032-L EVB S 32G |
| precision | FP16 (BSTNNX `f16`) |
| input | 256×256 RGB (per-variant see root README §2), batch 1 |
| metric | FPS, pure inference, submit+wait, no pre/post-processing |
| tool | `bsnn-sampbench`, board hardware pipeline |
| iterations | 1000, 4 parallel |
| runtime | libbsnnrt v1.5.7 |

## Measured FPS

| model | FPS |
|---|---:|
| `fastvit_t8.apple_in1k` | 3178.05 |
| `fastvit_s12.apple_in1k` | 2375.73 |
| `fastvit_sa12.apple_in1k` | 2041.97 |
| `fastvit_ma36.apple_in1k` | 685.60 |

## Reproduce

```bash
# host side deploy
bash tools/deploy_to_board.sh <board-ip> <password> a2000l

# single model on the board
/userdata/bsnn/app/bsnn-sampbench -m model/a2000l/<variant>/metadata.bin -l 1000 -p 4

# all 4 variants on the board
bash tools/benchmark_all.sh a2000l 1000
```

Functional check, top-5 output:

```bash
cd runtime/cpp && bash build.sh
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/fastvit_t8.apple_in1k
```

Environment: [runtime_envs.md](../../runtime_envs.md); per-package SHA256: [manifest.yaml](../../manifest.yaml).
