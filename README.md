# Autoware デモ集

Docker で Autoware 2.1.1 (ROS 2 Jazzy) のデモを動かすためのスクリプト集です。

## デモ一覧

| ディレクトリ | 内容 |
|---|---|
| [`planning-sim/`](planning-sim/README.md) | Planning Simulator (ルールベースの経路計画)。通常走行と、歩行者・駐車車両への対応 |
| [`diffusion-planner/`](diffusion-planner/README.md) | 同じコースを AI の経路計画 (Diffusion Planner) で走る。GPU の計測付き |
| [`awsim/`](awsim/README.md) | 新宿を再現した 3D シミュレータ AWSIM の中を、LiDAR とカメラの認識も含めて自動運転する |

どのデモにどのくらいの PC が要るかは、[必要な PC の性能](docs/hardware.md)にまとめています。

## 必要なもの

- Docker と X11 (Xwayland 可) のデスクトップ環境
- NVIDIA の GPU と nvidia-container-toolkit (なければ `AW_RENDER=software` を指定)
- Autoware のサンプル地図 (約 16MB)。`awsim` だけなら不要

  ```bash
  mkdir -p ~/autoware_map && cd ~/autoware_map
  curl -L -o sample-map-planning.zip 'https://docs.google.com/uc?export=download&id=1499_nsbUbIeturZaDj7jhUownh5fvXHd'
  unzip sample-map-planning.zip
  ```

イメージがなければ、初回起動時に自動でダウンロードされます。

## 構成

```text
common/      全デモ共用。Docker の起動オプション (autoware.sh)、通信設定、RViz 設定、
             走行操作の Python モジュール (awdemo.py)
<デモ名>/    start.sh (起動)、README.md (使い方)、そのデモ専用のファイル
docs/        測定結果などのまとめ
```

## デモの追加

1. ディレクトリを作り、`planning-sim/start.sh` をコピーする
2. `AW_NAME` (コンテナ名) と、`aw_run` に渡す起動コマンドを変える
3. 必要なら `aw_run` の前に、追加の Docker オプション (`AW_DOCKER_ARGS=(-v ...)` など) や、別のイメージ (`AW_IMAGE=universe-cuda-jazzy-2.1.1` など) を指定する
4. 走行を自動化するなら、`common/awdemo.py` を使った Python スクリプトを書き、`aw_python` で実行する (例: `planning-sim/drive.sh`)
5. 上のデモ一覧に 1 行足す

全デモの版を上げるときは、`common/autoware.sh` の `AW_IMAGE` の初期値を変えます。

## この構成にしている理由

- **描画:** 標準は NVIDIA の GPU 描画。Ubuntu 26.04 と古いドライバ 560.35.05 の組み合わせでは、RViz も `glxgears` も `libGLX_nvidia` 内で segfault した。ドライバ 620.85.02 とカーネル 7.0 への更新で解消した (RTX 2060)。コンテナに `/dev/dri` を渡さないと、エラーは出ずに 3D 表示だけが黒くなる。GPU を使えない環境では `AW_RENDER=software ./start.sh` で起動する。
- **`common/cyclonedds.xml`:** イメージ標準の設定は 10MB の受信バッファを必須とし、ホストの `net.core.rmem_max` が小さいと起動に失敗するため、その条件を外した。
- **`--net=host` を使わない:** ROS の通信をコンテナ内に閉じ、ホストの設定変更を不要にするため。

## ライセンス

[Apache License 2.0](LICENSE)。流用したファイルの著作権表示は [`NOTICE`](NOTICE) にあります。
AWSIM、AI モデル、地図、Docker イメージは含んでいません。それぞれの配布元のライセンスに従ってください。

## 出典

`common/autoware.rviz` は [autoware_launch](https://github.com/autowarefoundation/autoware_launch) (Apache License 2.0) の `autoware.rviz` を元に、カメラの Target Frame を `base_link` に変更したものです。
`common/cyclonedds.xml` は Autoware 2.1.1 の Docker イメージに含まれる設定を元にしています。
