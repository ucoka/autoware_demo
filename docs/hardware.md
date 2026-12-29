# 必要な PC の性能

「どこまでの PC が要るか」を、1 台の PC で実際に動かして調べたまとめです (2026-12-29)。

**結論: 何をするかで決まる。** RTX 2060 (6GB) と RAM 32GB でも、AWSIM の中で認識から制御まで一通り動く。ただし GPU メモリはほぼ上限で、AWSIM に重いものを足す余地は小さい。

## 測定した PC

| 項目 | 内容 |
|---|---|
| CPU / RAM | Core i7-10700F / 32GB (スワップなし) |
| GPU | GeForce RTX 2060 6GB、ドライバ 620.85.02 |
| OS | Ubuntu 26.04.1、カーネル 7.0 |
| ソフトウェア | Autoware 2.1.1 (Docker)、AWSIM 2.1.2 軽量版 |

## 測定結果

GPU メモリは、デスクトップなど (約 0.3〜0.4GB) を含む PC 全体の値です。

| デモ | GPU メモリ | コンテナの RAM | 備考 |
|---|---|---|---|
| [`planning-sim`](../planning-sim/README.md) | 約 0.5GB | 約 1.5GB | RViz は毎秒 31 コマ |
| [`diffusion-planner`](../diffusion-planner/README.md) | 約 0.9GB | 約 2GB | 1 周期の処理は約 50ms (制限は 100ms) |
| [`awsim`](../awsim/README.md) (AWSIM だけ) | 約 4.2GB | 約 4.4GB | |
| `awsim` (Autoware も接続) | 5.2〜5.4GB | 合計 約 12〜14GB | RViz は CPU で描画し、毎秒 3 コマ |

`planning-sim` と `diffusion-planner` の RAM は、RViz なしで測った値です。

## できること

◎ 余裕がある、○ できる、△ ぎりぎりか条件付き、× できない。

RTX 2060 の「見込み」は測定値からの推測。**RTX 3060 と RTX 5060 Ti の列は、手元にないためすべて推測**で、RTX 2060 に対して次のように考えた。

- RTX 3060 12GB: GPU メモリが 2 倍、速さが約 1.15〜1.2 倍
- RTX 5060 Ti 16GB: GPU メモリが約 2.7 倍、速さが約 1.6〜1.9 倍 (ゲームの[比較](https://technical.city/en/video/GeForce-RTX-2060-vs-GeForce-RTX-5060-Ti-16-GB)などからの概算)

| やりたいこと | RTX 2060 6GB | RTX 3060 12GB (推測) | RTX 5060 Ti 16GB (推測) |
|---|---|---|---|
| 経路計画や制御を試す (`planning-sim`) | ◎ | ◎ 差はほぼない | ◎ 差はほぼない |
| AI の経路計画を試す (`diffusion-planner`) | ◎ | ◎ 差は小さい | ◎ 1 周期の処理は短くなりそう |
| AWSIM で、認識も含めて走らせる | ○ メモリはほぼ上限。RViz は CPU で描画し、毎秒 3 コマ | ◎ メモリに約 6GB の余裕。RViz も GPU で描画できる | ◎ メモリに約 10GB の余裕。RViz も GPU で描画できる |
| 記録データ (rosbag) で認識 AI を試す | ○ の見込み | ◎ | ◎ |
| AWSIM と Diffusion Planner を同時に動かす | △ の見込み (計算上は約 5.8GB) | ○ | ◎ |
| 高画質版の AWSIM、カメラの追加、大きな認識 AI の追加 | × の見込み (メモリ不足) | △ メモリは足りそうだが、速さが足りない可能性がある | ○ メモリは足りそう。速さは AWSIM の推奨と同じくらい |
| 認識 AI の学習 (Autoware-ML) | × (対応する GPU の世代より古い) | △ 世代は対応。12GB で足りるかはモデル次第 | △ 世代は対応。16GB で足りるかはモデル次第 |

いずれも RAM 32GB の場合。

## GPU を買い替える目安

次のどれかをしたくなったら検討する。それまでは RTX 2060 で足りる。

- AWSIM に認識 AI やセンサーを足す
- AWSIM を日常的に使い、RViz も滑らかに表示する
- AI を学習させる

候補の考え方 (どちらも手元では試していない):

- **RTX 5060 Ti 16GB:** GPU メモリと速さの両方が上がるので、第一候補。速さは AWSIM の推奨 (RTX 2080 Ti) と同じくらい。このリポジトリの CUDA 版イメージ (CUDA 13.0、TensorRT 10.13) は、この GPU の世代 (Blackwell) に対応している。
- **RTX 3060 12GB:** 今のデモを余裕を持って動かすのが目的なら、これで足りそう。ただし速さは RTX 2060 から 2 割弱しか上がらず、AWSIM の推奨 (RTX 2080 Ti) には届かない。

AWSIM の推奨は RTX 2080 Ti 以上、RAM 32GB 以上 ([Quick Start](https://github.com/autowarefoundation/AWSIM/blob/main/docs/GettingStarted/QuickStartDemo/index.md))。

## GPU より先に確認すること

性能不足に見えて、設定が原因だったものがあります。

- **RAM が足りない:** AWSIM と Autoware を同時に動かすと 32GB を使い切り、デスクトップごと落ちた。原因はコンテナの「開けるファイル数」の上限が約 21 億だったことと、分割していない点群地図。対策後は合計 約 12〜14GB で済む。
  - 上限の件は、古い containerd (1.7 系) と LTTng-UST (2.14.1 以前と 2.15.0) の組み合わせで起きる。ROS 2 のプログラム 1 つごとに 256MB を使う ([LTTng の報告](https://bugs.lttng.org/issues/1438))。このリポジトリでは `common/autoware.sh` で上限を下げて避けている。Docker を更新して containerd を 2 系にしても解消する。
- **RViz が落ちる、3D 表示が黒い:** 古い NVIDIA ドライバと、コンテナに `/dev/dri` を渡していないことが原因だった ([README](../README.md#この構成にしている理由))。
- **OS を上げた後の更新漏れ:** Ubuntu を 22.04 から 26.04 に上げると、Docker などの配布元の登録が外れ、古い版のまま残ることがある。`apt list --installed | grep local` で、配布元のないパッケージを確認できる。
