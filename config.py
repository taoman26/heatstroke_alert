#!/usr/bin/env python3

# heatstrok_alert.py / co2_alert.py / rain_cloud_alert.py が共通で読み込む設定ファイル

# --- アラート有効化設定（run_alerts.sh で使用） ---
# Falseにすると、run_alerts.sh実行時にそのアラートプログラムはスキップされる
ENABLE_HEATSTROKE_ALERT = True
ENABLE_CO2_ALERT = True
ENABLE_RAIN_CLOUD_ALERT = True

# --- ThingSpeak設定（heatstrok_alert.py, co2_alert.py で使用） ---
THINGSPEAK_CHANNEL_ID = ""     # ここにあなたのThingSpeakのチャネルIDを設定
THINGSPEAK_READ_API_KEY = ""   # ここにあなたのThingSpeakのRead APIキーを設定
THINGSPEAK_BASE_URL = "https://api.thingspeak.com"

# --- 熱中症アラート設定（heatstrok_alert.py で使用） ---
TEMPERATURE_THRESHOLD = 28.0  # 温度閾値（℃）
HUMIDITY_THRESHOLD = 60.0     # 湿度閾値（%）
HEATSTROKE_LAST_ALERT_TIME_FILE = "/tmp/heatstroke_alert_last_time.txt"  # 最後のアラート時間を保存するファイルパス

# --- CO2アラート設定（co2_alert.py で使用） ---
CO2_THRESHOLD = 1000.0  # CO2閾値（ppm）
CO2_LAST_ALERT_TIME_FILE = "/tmp/co2_alert_last_time.txt"  # 最後のアラート時間を保存するファイルパス

# --- 雨雲接近アラート設定（rain_cloud_alert.py で使用） ---
YOLP_BASE_URL = "https://map.yahooapis.jp/weather/V1/place"
LATITUDE = 35.681236    # 監視したい地点の緯度を設定（ダミー値: 東京駅）
LONGITUDE = 139.767125  # 監視したい地点の経度を設定（ダミー値: 東京駅）
YOLP_APPID = "YOUR_APPID"  # ここにあなたのYahoo!デベロッパーネットワークのappidを設定

# --- アラート間隔（heatstrok_alert.py, co2_alert.py で使用） ---
ALERT_INTERVAL = 1800  # 30分（秒単位）- 同じアラートを繰り返し送信しないための間隔

# --- Alexa設定（3プログラム共通） ---
ALEXA_DEVICE_NAME = "リビングルーム"  # Alexaデバイス名を設定（例：リビングルーム）
ALEXA_CONTROL_PATH = "/path/to/alexa_remote_control.sh"  # alexa_remote_control.shのフルパス
