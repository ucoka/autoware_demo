#!/bin/bash
# Download the Diffusion Planner v5.0 model (about 120 MB, Apache-2.0) from Hugging Face
set -euo pipefail
dir=$HOME/autoware_data/ml_models/diffusion_planner/v5.0
url=https://huggingface.co/AutowareFoundation/diffusion_planner/resolve/v5.0
mkdir -p "$dir"
cd "$dir"
for f in diffusion_planner{,_encoder,_decoder,_turn_indicator}.onnx diffusion_planner.param.json; do
    [ -f "$f" ] && continue
    echo "downloading $f"
    curl -fL --progress-bar -o "$f.part" "$url/$f"
    mv "$f.part" "$f"
done
sha256sum -c <<'SUMS'
87a0969ded325fe52ecfec59beb717976396ebfb6800e2cfe2b9f34238d32c77  diffusion_planner.onnx
eb30c0c0c8e80b8460d293d600c7b8c9e21f615ff6ce8de5ed01670c3d1057ca  diffusion_planner_decoder.onnx
2856886a3ed63b963cb18b457876d0bbd8916d345549ee5f199ceb49e3fcca49  diffusion_planner_encoder.onnx
07acfb58a5de1f25587fa86deb39a6de5605f8d93518e97f960ee27145f4a732  diffusion_planner_turn_indicator.onnx
ee3145b68fd1e1e44e532933dfe66cfee4384fbd637382c87ab5190c66a8e268  diffusion_planner.param.json
SUMS
