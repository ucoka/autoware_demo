#!/bin/bash
# Download AWSIM (lightweight and full) to ~/awsim, its Shinjuku map to ~/autoware_map, and the
# models for object and traffic light recognition to ~/autoware_data/ml_models
set -e
URL=https://github.com/autowarefoundation/AWSIM/releases/download

fetch() { # <release/file> <sha256> <directory to extract into>
    local zip=$3.zip
    if [[ -d $3 ]]; then echo "already there: $3"; return; fi
    mkdir -p "$(dirname "$3")"
    curl -fL --no-progress-meter -C - -o "$zip" "$URL/$1"
    echo "$2  $zip" | sha256sum -c -
    rm -rf "$3.part"
    unzip -q "$zip" -d "$3.part"
    mv "$3.part" "$3"
    rm "$zip"
}

fetch_model() { # <repository> <version> <file> [sha256]
    local out=$HOME/autoware_data/ml_models/$1/$3
    [[ -f $out ]] && return
    mkdir -p "$(dirname "$out")"
    curl -fsSL -o "$out.part" "https://huggingface.co/AutowareFoundation/$1/resolve/$2/$3"
    [[ -z $4 ]] || echo "$4  $out.part" | sha256sum -c -
    mv "$out.part" "$out"
}

pids=()
fetch v2.1.2/AWSIM-Demo-Lightweight.zip 84ae45c1db95332cddbdbfde59e31bccf50f4dcb877ac40d8512ca537ee2e18f ~/awsim/lightweight & pids+=($!)
fetch v2.1.2/AWSIM-Demo.zip 666ff6fac6f95f9a5b86132114e8f3c8bd574d462ff47cfc1abe4361dfddb593 ~/awsim/full & pids+=($!)
fetch v2.0.0/Shinjuku-Map.zip f545e05d5ff3df2c7f51c57a8252003bee5777c055482e04dface02b93b579be ~/autoware_map/shinjuku & pids+=($!)
fetch_model lidar_centerpoint v4.1 base/ml_package.param.yaml & pids+=($!)
fetch_model lidar_centerpoint v4.1 base/detection_class_remapper.param.yaml & pids+=($!)
fetch_model lidar_centerpoint v4.1 base/pts_voxel_encoder.onnx dc1a876580d86ee7a341d543f8ade2ede7f43bd032dc5b44155b1f0175405764 & pids+=($!)
fetch_model lidar_centerpoint v4.1 base/pts_backbone_neck_head.onnx 3fe7e128955646740c41a25be0c8f141d5a94594fe79d7405fe2a859e391542e & pids+=($!)
fetch_model traffic_light_classifier v4.0 lamp_labels.txt & pids+=($!)
fetch_model traffic_light_classifier v4.0 lamp_labels_ped.txt & pids+=($!)
fetch_model traffic_light_classifier v4.0 lamp_recognizer_ml.param.yaml & pids+=($!)
fetch_model traffic_light_classifier v4.0 deploy_metadata.yaml & pids+=($!)
fetch_model traffic_light_classifier v4.0 traffic_light_classifier_mobilenetv2_batch_6.onnx e4792eed6a46fdbd02be2f3a4f1ce91f36fa77698493caf3102e445178c0f058 & pids+=($!)
fetch_model traffic_light_classifier v4.0 ped_traffic_light_classifier_mobilenetv2_batch_6.onnx b56700551254afa985916d03b74372ebc675f2d9b76ee0e39c46e88c37744a4f & pids+=($!)
fetch_model traffic_light_fine_detector v3.0 tlr_labels.txt & pids+=($!)
fetch_model traffic_light_fine_detector v3.0 deploy_metadata.yaml & pids+=($!)
fetch_model traffic_light_fine_detector v3.0 tlr_car_ped_yolox_s_batch_6.onnx 0b05a89fb30f1f92c6ec687d48e8ceda4da6f81cbd82d8a102d168753a6cedb6 & pids+=($!)
for pid in "${pids[@]}"; do wait "$pid"; done

# One big point cloud file makes Autoware use over 7 GB more memory, so split it into tiles
if [[ ! -d ~/autoware_map/shinjuku-split ]]; then
    docker run --rm --user "$(id -u):$(id -g)" --entrypoint python3 \
        -v ~/autoware_map:/maps -v "$(dirname "$(readlink -f "$0")")":/scripts:ro \
        ghcr.io/autowarefoundation/autoware:universe-cuda-jazzy-2.1.1 \
        /scripts/split_map.py /maps/shinjuku/Shinjuku-Map/map /maps/shinjuku-split
fi
echo "all files are ready"
