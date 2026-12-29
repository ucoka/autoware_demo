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

ルールベースは各 1 回、Diffusion Planner は `pedestrian` が 3 回、ほかは 1 回。隙間は、車両と障害物を長方形とみなした概算です。

| シナリオ | ルールベース | Diffusion Planner |
|---|---|---|
| `pedestrian` | 5.0m 手前で停止 | 6.4〜7.9m 手前で停止 |
| `parked-car` | 右に 0.20m よけ、隙間 0.54m | 右に 0.16m よけ、隙間 0.47m |
| `blocking-car` | 5.0m 手前で停止 | 右に寄りながら 1.4m 手前で停止 |

## 気づいた点

- ゴールの約 1.3m 手前で止まり、Autoware の「到着」にならない。`drive.py` は `STOPPED ... before the goal` と表示する。
- 走るたびに、止まる位置などが少し変わる。

## `Dockerfile` がある理由

公式の実行用イメージのままではうまく動かないため、`start.sh` が次の 2 点を変えたイメージを手元で作る。

- `demo_nodes_cpp` を足す。入っていないと起動に失敗する。
- 制御の `enable_keep_stopped_until_steer_convergence` を切る。軌道の終点が 1 秒間に 0.3m 以上動く間は停車を続ける設定で、AI の軌道は終点がいつも揺れるため、発進まで 1 分前後待つことがあった。切った後は約 3 秒で発進する。
