简体中文 | [English](./README_en.md)

# runtime — 板端部署 demo

> 目标芯片 **NX-7100-D032-L**，C++ 与 Python 两种实现共用同一套模型包。

| 目录 | 说明 |
|---|---|
| `cpp/` | C++ demo，CMake，链接 libbsnnrt 与 OpenCV |
| `python/` | Python demo，ctypes 直调 libbsnnrt，自包含，无需 pybsnn wheel |

## C++ demo

```bash
cd cpp && bash build.sh                      # 板上编译

# 零参数默认跑 test_data 样例图
./build/fastvit_demo

# 指定输入与模型
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant>

# 连续 100 帧 FPS
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant> --loop 100
```

## Python demo

```bash
cd python
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant>
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant> --loop 100   # 附 FPS
```

> 前置条件：libbsnnrt 与 OpenCV 4.x（C++），均为板端出厂镜像自带；Python 侧只需 numpy + cv2 + ctypes。
