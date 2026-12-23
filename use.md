简体中文 | [English](./use_en.md)

# use — 目录说明

1. `model/`
   - NX-7100-D032-L BSTNNX FP16 编译产物，共 4 个包，每包 5 个文件
2. `runtime/`
   - 板端部署工程：`cpp/` 为 CMake C++ demo，`python/` 为 ctypes 直调 libbsnnrt 的 Python demo
3. `conversion/`
   - 模型编译：timm 权重到 onnx 导出脚本、上游资产已入库、批量编译脚本
4. `evaluator/`
   - 精度验证：MAE 与余弦相似度，ImageNet 随机 100 张，双后端
5. `benchmarks/`
   - 板端 FPS 实测结果与复现方法
6. `test_data/`
   - 测试图
7. `tools/`
   - 包完整性校验、资产校验、上板部署、benchmark 脚本
