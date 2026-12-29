# Planning Simulator

ルールベースの経路計画で、車両をシミュレーション上で走らせるデモです。GPU 推論は使いません。

- 地図: `~/autoware_map/sample-map-planning`

## 使い方

端末 1 でシミュレータを起動します。終了は `Ctrl+C` です。

```bash
./start.sh
./start.sh rviz:=false   # launch の引数を追加できる
```

RViz に地図が出たら (30 秒ほど)、端末 2 で走行させます。

```bash
./drive.sh
```

車両をスタート地点へ戻し、約 100m 先のゴールまで自動走行します。設定済みのルートと、置いてある障害物は消去されます。
`DRIVE_RESULT=ARRIVED` と出れば成功です。

### 障害物のシナリオ

`./drive.sh <シナリオ>` で、コース上に障害物を置いて走ります。

| シナリオ | 障害物 | 車両の動き |
|---|---|---|
| `clear` (省略時) | なし | そのまま走る |
| `pedestrian` | 車線の中央に立つ歩行者 | 手前で停止し、歩行者が去ると再発進する |
| `parked-car` | 路肩寄りの駐車車両 | 車線内で右に約 0.2m よけて、止まらずに通過する |
| `blocking-car` | 車線に大きくはみ出した駐車車両 | 通れる幅がないと判断して停止し、車が去ると再発進する |

`parked-car` のよけ幅が小さいのは、このサンプル地図では対向車線が隣の車線として登録されておらず、対向車線にはみ出してよけることができないためです。

シナリオは `drive.py` の `SCENARIOS` に 1 行足せば増やせます。

## RViz で手動操作する場合

1. **2D Pose Estimate** で車線上に初期位置を指定し、2〜3 秒待つ
2. ルートが残っていれば **Clear Route** を押す
3. **2D Goal Pose** でゴールを指定する
4. AutowareStatePanel の **Auto** を押す

障害物は **2D Dummy Pedestrian** などのツールで置けます。**2D Dummy Car** は標準で時速約 11km (3m/s) で動くので、止めて置くには Tool Properties の Velocity を 0 にします。
