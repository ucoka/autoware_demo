# Diffusion Planner

経路計画を、ルールベースから AI (拡散モデル) に替えて走らせるデモです。地図・コース・シナリオは [`planning-sim`](../planning-sim/README.md) と同じなので、動きを見比べられます。

- NVIDIA の GPU とドライバ 580 以降が必要 (CUDA 13.0)
- 使う AI は経路計画だけ。周囲の物体は、シミュレータが作る模擬データ

## 使い方

```bash
./download_model.sh   # 最初の 1 回だけ。モデル v5.0 (約 120MB) を ~/autoware_data/ml_models に置く
./start.sh            # 端末 1。初回はイメージの取得 (圧縮で 5.4GB) とモデルの変換 (1〜2 分) がある
./drive.sh            # 端末 2。シナリオは planning-sim と同じ (pedestrian など)
./measure.sh          # 端末 3。走行中に GPU メモリと推論時間を 25 秒間測る
```

## 測定結果

RTX 2060 6GB、ドライバ 620.85.02、Autoware 2.1.1、モデル v5.0 (multi_step、10 ステップ、FP32、TensorRT)、2026-12-29。

| 項目 | 値 |
|---|---|
| 経路計画の GPU メモリ | 約 450 MiB |
| PC 全体の GPU メモリ (RViz、デスクトップ込み) | 約 940 MiB |
| 推論時間 | 中央値 45〜47 ms、最大 50 ms |
| 推論を含む処理時間 | 中央値 50〜52 ms、最大 55 ms (周期は 100 ms) |
| GPU 使用率 | 平均 約 50 % |

## ルールベースとの比較

各シナリオ 1 回ずつ。隙間は、車両と障害物を長方形とみなした概算です。

| シナリオ | ルールベース | Diffusion Planner |
|---|---|---|
| `pedestrian` | 5.0m 手前で停止 | 6.1m 手前で停止 |
| `parked-car` | 右に 0.20m よけ、隙間 0.54m | 右に 0.17m よけ、隙間 0.48m |
| `blocking-car` | 5.0m 手前で停止 | 右に 0.25m 寄り、2.1m 手前で停止 |

## 気づいた点

- ゴールの約 1.3m 手前で止まり、Autoware の「到着」にならない。`drive.py` は `STOPPED ... before the goal` と表示する。
- 走るたびに動きが変わる。発進まで 30 秒以上待つことや、障害物のかなり手前で一度減速することがあった。

## `Dockerfile` がある理由

公式の実行用イメージには `demo_nodes_cpp` が入っておらず、Diffusion Planner の起動に失敗する。`start.sh` が、これを足したイメージを手元で作る。
