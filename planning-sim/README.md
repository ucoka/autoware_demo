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

車両をスタート地点へ戻し、約 100m 先のゴールまで自動走行します。設定済みのルートは消去されます。
`DRIVE_RESULT=ARRIVED` と出れば成功です。

## RViz で手動操作する場合

1. **2D Pose Estimate** で車線上に初期位置を指定し、2〜3 秒待つ
2. ルートが残っていれば **Clear Route** を押す
3. **2D Goal Pose** でゴールを指定する
4. AutowareStatePanel の **Auto** を押す
