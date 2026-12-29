# AWSIM

新宿を再現した 3D シミュレータ AWSIM の中を、Autoware で自動運転するデモです。`planning-sim` と違い、LiDAR とカメラの模擬データから、自己位置・周囲の物体・信号を Autoware が自分で認識して走ります。

- NVIDIA の RTX GPU とドライバ 580 以降が必要。AWSIM の推奨は RTX 2080 Ti 以上、RAM 32GB 以上
- ほかのデモのシミュレータは止めてから使う

## 使い方

```bash
./download.sh                 # 最初の 1 回だけ。約 2.2GB を取得し、展開後は約 7.5GB
./start_autoware.sh prepare   # 最初の 1 回だけ。AI モデルを GPU 用に変換する (約 3 分)

./start_awsim.sh              # 端末 1。街が表示されるまで約 20 秒
./start_autoware.sh           # 端末 2。準備ができるまで約 1 分
./drive.sh                    # 端末 3。道なりに約 200m 走る。./drive.sh 400 で距離を指定
```

- 走り終えた位置から、続けて `./drive.sh` を実行できる。最初の位置に戻すには AWSIM と Autoware を起動し直す。
- `./start_awsim.sh full` で高画質版を起動できる (この PC では未確認)。
- AWSIM の画面で、視点の変更、手動運転 (`D` キーと矢印キー)、周囲の車の台数の変更ができる。

## 測定結果

RTX 2060 6GB、Core i7-10700F、RAM 32GB、AWSIM 2.1.2 軽量版、Autoware 2.1.1、2026-12-29。

| 項目 | AWSIM だけ | Autoware も接続 |
|---|---|---|
| GPU メモリ (PC 全体) | 4.2GB | 5.2GB |
| RAM | 4.4GB | AWSIM 3〜4GB + Autoware 8.4〜9.7GB |

LiDAR 10Hz、物体認識 10Hz で動き、200m の走行 2 回とも目的地に到着した。

## メモリを使い切らないための工夫

最初は RAM 32GB を使い切り、デスクトップごと落ちた。次の対策を入れてある。

- **開けるファイル数の上限を下げる** (`common/autoware.sh`)。Docker の既定値が約 21 億で、ROS 2 のプログラム 1 つごとに 256MB を無駄に使っていた。
- **点群地図を 20m 四方に分割する** (`split_map.py`)。1 ファイルのままだと、点群処理のプログラムが 7GB を超える。
- **RViz を CPU で描画する** (`start_autoware.sh`)。GPU メモリを約 0.4GB 空ける代わりに、RViz の表示は毎秒 3 コマ程度になる。
- **コンテナに RAM の上限をかける** (`common/autoware.sh`)。超えても、止まるのはコンテナの中だけになる。

GPU メモリには上限をかけられない。残りは約 0.9GB なので、GPU を使うほかのアプリは閉じておく。
