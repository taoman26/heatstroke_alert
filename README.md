# アラートシステム

このリポジトリには、センサーデータや気象情報を監視し、閾値・判定条件を満たした場合にAlexaを使ってアラートを発話する3つのプログラムと、それらをまとめて実行するシェルスクリプトが含まれています。

- `heatstrok_alert.py` — 熱中症アラート（ThingSpeakの温度・湿度データを監視）
- `co2_alert.py` — CO2アラート（ThingSpeakのCO2濃度データを監視）
- `rain_cloud_alert.py` — 雨雲接近アラート（Yahoo! YOLP 気象情報APIの降水強度を監視）
- `run_alerts.sh` — 上記3プログラムをまとめて実行するシェルスクリプト
- `config.py` — 3プログラムが共通で読み込む設定ファイル（ThingSpeak・Alexa・YOLPなどの設定はすべてここに集約）

## 必要条件

- Python 3.6以上
- `requests`ライブラリ
- `alexa-remote-control`が適切にセットアップされていること
- （`rain_cloud_alert.py`のみ）Yahoo!デベロッパーネットワークのアプリケーションID（appid）

## インストール方法

1. 必要なPythonパッケージをインストールします：

```bash
pip install -r requirements.txt
```

2. `alexa-remote-control`をセットアップします（まだの場合）：

```bash
git clone https://github.com/thorsten-gehrig/alexa-remote-control.git
cd alexa-remote-control
# alexa-remote-controlのセットアップ手順に従ってセットアップを完了させてください
```

3. `rain_cloud_alert.py`を使う場合は、Yahoo!デベロッパーネットワークでアプリケーションIDを取得します：

- https://e.developer.yahoo.co.jp/register にアクセスし、アプリケーションを登録してappidを取得してください。

## 設定方法

3プログラムの設定はすべて `config.py` に集約されています。各プログラムはこのファイルを共通で読み込むため、設定はここを1箇所編集するだけで済みます。

```python
# アラート有効化設定（run_alerts.sh で使用）
ENABLE_HEATSTROKE_ALERT = True
ENABLE_CO2_ALERT = True
ENABLE_RAIN_CLOUD_ALERT = True

# ThingSpeak設定（heatstrok_alert.py, co2_alert.py で使用）
THINGSPEAK_CHANNEL_ID = ""     # あなたのThingSpeakのチャネルID
THINGSPEAK_READ_API_KEY = ""   # あなたのThingSpeakのRead APIキー

# 熱中症アラート設定（heatstrok_alert.py で使用）
TEMPERATURE_THRESHOLD = 28.0  # 温度閾値（℃）
HUMIDITY_THRESHOLD = 60.0     # 湿度閾値（%）

# CO2アラート設定（co2_alert.py で使用）
CO2_THRESHOLD = 1000.0  # CO2閾値（ppm）

# 雨雲接近アラート設定（rain_cloud_alert.py で使用）
LATITUDE = 35.681236    # 監視したい地点の緯度
LONGITUDE = 139.767125  # 監視したい地点の経度
YOLP_APPID = "YOUR_APPID"  # あなたのYahoo!デベロッパーネットワークのappid

# アラート間隔（heatstrok_alert.py, co2_alert.py で使用）
ALERT_INTERVAL = 1800  # 30分（秒単位）

# Alexa設定（3プログラム共通）
ALEXA_DEVICE_NAME = "リビングルーム"  # Alexaデバイス名
ALEXA_CONTROL_PATH = "/path/to/alexa_remote_control.sh"  # alexa_remote_control.shのフルパス
```

`heatstrok_alert.py`のThingSpeak連携では`field1`が温度、`field3`が湿度、`co2_alert.py`では`field2`がCO2濃度として読み込まれます（フィールド番号を変更したい場合は各プログラム内の`get_thingspeak_data()`を編集してください）。

`ENABLE_HEATSTROKE_ALERT`・`ENABLE_CO2_ALERT`・`ENABLE_RAIN_CLOUD_ALERT`は、`run_alerts.sh`実行時にそのアラートプログラムを実行するかどうかを切り替えるフラグです。`False`にすると、`run_alerts.sh`はそのプログラムの実行をスキップします（各プログラムを`python3`で直接実行した場合はこのフラグの影響を受けません）。

## 各プログラムの説明

### heatstrok_alert.py（熱中症アラート）

ThingSpeakから温度と湿度データを取得し、設定された閾値を超えた場合にAlexaを使って熱中症アラートを発話します。設定は`config.py`の`THINGSPEAK_CHANNEL_ID`・`THINGSPEAK_READ_API_KEY`・`TEMPERATURE_THRESHOLD`・`HUMIDITY_THRESHOLD`・`ALERT_INTERVAL`・`ALEXA_DEVICE_NAME`・`ALEXA_CONTROL_PATH`を使用します。

- 設定した閾値（温度28℃以上かつ湿度60%以上）を超えた場合にのみアラートを発話します。
- 前回のアラートから設定時間（デフォルトは30分）経過するまで、新たなアラートは発話されません。
- 前回のアラート時間は `/tmp/heatstroke_alert_last_time.txt` に保存されるため、システム再起動後はリセットされます。

単体で実行する場合：

```bash
python3 heatstrok_alert.py
```

### co2_alert.py（CO2アラート）

ThingSpeakから二酸化炭素(CO2)濃度データを取得し、設定された閾値を超えた場合にAlexaを使って換気アラートを発話します。設定は`config.py`の`THINGSPEAK_CHANNEL_ID`・`THINGSPEAK_READ_API_KEY`・`CO2_THRESHOLD`・`ALERT_INTERVAL`・`ALEXA_DEVICE_NAME`・`ALEXA_CONTROL_PATH`を使用します。

- 設定した閾値（CO2濃度1000ppm以上）を超えた場合にのみアラートを発話します。
- 前回のアラートから設定時間（デフォルトは30分）経過するまで、新たなアラートは発話されません。
- 前回のアラート時間は `/tmp/co2_alert_last_time.txt` に保存されるため、システム再起動後はリセットされます。

単体で実行する場合：

```bash
python3 co2_alert.py
```

### rain_cloud_alert.py（雨雲接近アラート）

Yahoo! YOLP 気象情報APIから指定した緯度経度の降水強度（Rainfall）を取得し、雨雲の接近状況を判定してAlexaを使ってアラートを発話します。画像や地図タイルを返すAPIは使用せず、JSON形式の気象情報APIのみを利用します。設定は`config.py`の`LATITUDE`・`LONGITUDE`・`YOLP_APPID`・`ALEXA_DEVICE_NAME`・`ALEXA_CONTROL_PATH`を使用します。

取得した降水強度（mm/h）に応じて、以下のとおり文字判定を行います。

| 降水強度 | 判定結果 |
| --- | --- |
| 0 mm/h | 雨雲なし |
| 0.1〜1 mm/h未満 | 雨雲接近 |
| 1〜10 mm/h未満 | 雨雲通過中 |
| 10 mm/h以上 | 強い雨（警戒） |

Alexaへの発話は「雨雲接近」と判定された場合のみ行われます。それ以外の判定結果（雨雲なし／雨雲通過中／強い雨（警戒）)の場合は、他の2プログラムと同様にログへの出力のみとなります。

単体で実行する場合：

```bash
python3 rain_cloud_alert.py
```

実行すると、判定結果の文字列・降水強度の数値・発話内容が標準出力に表示されます。

```
判定結果: 雨雲接近
降水強度: 0.5 mm/h
発話内容: 雨雲接近。現在の降水強度は0.5ミリメートル毎時です。
```

## run_alerts.sh（3プログラムの同期実行）

`heatstrok_alert.py` → `co2_alert.py` → `rain_cloud_alert.py` の3プログラムを個別に手動実行・cron登録する代わりに、`run_alerts.sh`を使うとまとめて実行できます。

```bash
./run_alerts.sh
```

- `rain_cloud_alert.py` → `heatstrok_alert.py` → `co2_alert.py` の順に同期（逐次）実行します。
- `config.py`の`ENABLE_HEATSTROKE_ALERT`・`ENABLE_CO2_ALERT`・`ENABLE_RAIN_CLOUD_ALERT`が`False`のプログラムは実行をスキップします。
- 3プログラム分の標準出力・標準エラー出力をまとめて `/tmp/alert.log` に書き込みます。**実行するたびにファイルを上書き**するため、常に最新の実行結果のみが残ります。
- 各プログラムの出力は `--- rain_cloud_alert.py ---` のような区切り行で見分けられ、スキップされたプログラムは `--- co2_alert.py (ENABLE_CO2_ALERT=Falseのためスキップ) ---` のように出力されます。
- 途中の1プログラムが失敗（異常終了）しても、後続のプログラムは実行されます。

定期的に実行させたい場合は、個別のプログラムではなく`run_alerts.sh`をcronに登録してください：

```bash
# 10分ごとに実行する例
crontab -e
```

そして以下の行を追加：

```
*/10 * * * * /home/あなたのパス/heatstroke_alert/run_alerts.sh
```

## ログについて

- 各プログラム（`heatstrok_alert.py` / `co2_alert.py` / `rain_cloud_alert.py`）は、Linuxのシステムログ機能（syslog）にもログを出力します。システムによってログの場所は異なりますが、通常は `/var/log/syslog`（Debian系）または `/var/log/messages`（Red Hat系）に出力されます。

```bash
# Ubuntuなどのシステムの場合
grep -E "heatstroke_alert|co2_alert|rain_cloud_alert" /var/log/syslog

# CentOSなどのシステムの場合
grep -E "heatstroke_alert|co2_alert|rain_cloud_alert" /var/log/messages
```

- システムログは通常、`logrotate`によって自動的にローテーションされ、肥大化を防止します。
- もしシステムログへのアクセス権限がない環境で実行すると、標準出力にのみログが出力されます。
- `run_alerts.sh`経由で実行した場合、3プログラム分の標準出力・標準エラーは `/tmp/alert.log` にもまとめて出力されます（実行のたびに上書き）。

## alexa-remote-controlについて

- 各プログラムでは `alexa_remote_control.sh` スクリプトを使用します。
- 環境によってパスが異なるため、`config.py`の`ALEXA_CONTROL_PATH` 変数にフルパスを設定する必要があります。
- 例: `/home/username/alexa-remote-control/alexa_remote_control.sh`
- alexa-remote-controlが正しく設定されていないと、Alexaでのアナウンスが失敗します。
