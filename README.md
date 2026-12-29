# Autoware Planning Simulator デモ

Docker で Autoware の Planning Simulator を動かすためのスクリプト集です。

## 必要なもの

- Docker と X11 (Xwayland 可) のデスクトップ環境
- サンプル地図: `~/autoware_map/sample-map-planning`

イメージがなければ、初回起動時に自動でダウンロードされます。

## 使い方

端末 1 でシミュレータを起動します。2 つの版はコンテナ名が同じなので、同時には起動できません。

```bash
./planning_sim_2.1.1.sh      # Autoware 2.1.1 (ROS 2 Jazzy)
./planning_sim_2024.10.sh    # Autoware 2024.10 相当 (ROS 2 Humble)
```

RViz に地図が出たら (30 秒ほど)、端末 2 で走行させます。

```bash
./drive.sh
```

車両をスタート地点へ戻し、約 100m 先のゴールまで自動走行します。設定済みのルートは消去されます。
`DRIVE_RESULT=ARRIVED` と出れば成功です。終了は端末 1 で `Ctrl+C`。

### RViz で手動操作する場合

1. **2D Pose Estimate** で車線上に初期位置を指定し、2〜3 秒待つ
2. ルートが残っていれば **Clear Route** を押す
3. **2D Goal Pose** でゴールを指定する
4. AutowareStatePanel の **Auto** を押す

車両が見えないときは、Views パネルの Target Frame を `base_link` にします (2.1.1 用の設定では変更済み)。

## ファイル

| ファイル | 内容 |
|---|---|
| `planning_sim_2.1.1.sh` / `planning_sim_2024.10.sh` | シミュレータの起動 |
| `drive.sh` / `drive.py` | 固定ルートの自動走行 (両方の版に対応) |
| `cyclonedds.xml` | 2.1.1 用の通信設定 |
| `autoware211.rviz` | 2.1.1 用の RViz 設定 |

## この構成にしている理由

- **ソフトウェア描画:** RTX 2060 / ドライバ 560.35.05 の環境では、NVIDIA 描画にすると RViz が `libGLX_nvidia` 内で segfault する (両方の版で確認)。
- **CycloneDDS (2024.10):** 標準の Fast DDS では応答がタイムアウトし、lanelet2 地図が読み込まれなかった。
- **`cyclonedds.xml` (2.1.1):** イメージ標準の設定は 10MB の受信バッファを必須とし、ホストの `net.core.rmem_max` が小さいと起動に失敗するため、その条件を外した。
- **`--net=host` を使わない:** ROS の通信をコンテナ内に閉じ、ホストの設定変更を不要にするため。

## 出典

`autoware211.rviz` は [autoware_launch](https://github.com/autowarefoundation/autoware_launch) (Apache License 2.0) の `autoware.rviz` を元に、カメラの Target Frame を `base_link` に変更したものです。
`cyclonedds.xml` は Autoware 2.1.1 の Docker イメージに含まれる設定を元にしています。
