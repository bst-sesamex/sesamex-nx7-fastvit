简体中文 | [English](./README.md)

# runtime — On-board demos

> Target chip **NX-7100-D032-L**. The C++ and Python demos share the same model packages.

| directory | description |
|---|---|
| `cpp/` | C++ demo, CMake, links libbsnnrt + OpenCV |
| `python/` | Python demo calling libbsnnrt via ctypes, self-contained, no pybsnn wheel |

## C++ demo

```bash
cd cpp && bash build.sh                      # build on board

# no-arg default: the test_data sample image
./build/fastvit_demo

# explicit input & model
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant>

# FPS over 100 frames
./build/fastvit_demo -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant> --loop 100
```

## Python demo

```bash
cd python
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant>
python3 pybsnn_demo.py -i ../../test_data/sample.jpg -m ../../model/a2000l/<variant> --loop 100   # with FPS
```

> Prerequisites: libbsnnrt and OpenCV 4.x (C++), both ship with the board's factory
> image; the Python demo only needs numpy + cv2 + ctypes.
