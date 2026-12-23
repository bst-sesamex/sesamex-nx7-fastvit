#!/bin/sh
# Run the C++ demo on the repository test image. Executed from runtime/cpp on
# the board after build.sh. VARIANT below picks the package under
# model/a2000l/; edit it to test the other variants.
set -e
APP="./build/fastvit_demo"
MODEL_ROOT="../../model/a2000l"
VARIANT="fastvit_t8.apple_in1k"
IMAGE="../../test_data/sample.jpg"
echo "[Info] model root: $MODEL_ROOT"
mkdir -p ./output
echo "============== Running $VARIANT =============="
"$APP" -i "$IMAGE" -m "$MODEL_ROOT/$VARIANT" -o "./output/${VARIANT}_inferresult.jpg"
echo "[Info] output in ./output/"
