#!/usr/bin/env python3

import requests
import json
import subprocess
import time
import logging
import logging.handlers
import os
from datetime import datetime

# ログ設定
try:
    # syslogハンドラーを使用してシステムログに出力
    syslog_handler = logging.handlers.SysLogHandler(address='/dev/log', facility=logging.handlers.SysLogHandler.LOG_LOCAL0)
    syslog_handler.setFormatter(logging.Formatter('heatstroke_alert: %(levelname)s - %(message)s'))

    # コンソール出力用ハンドラー
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    # ロガーの設定
    logger = logging.getLogger("HeatstrokeAlert")
    logger.setLevel(logging.INFO)
    logger.addHandler(syslog_handler)
    logger.addHandler(console_handler)
    
except Exception as e:
    # syslogに接続できない場合は標準出力のみに出力
    print(f"システムログへの接続に失敗しました: {str(e)}")
    print("標準出力のみにログを出力します")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    )
    logger = logging.getLogger("HeatstrokeAlert")

# 設定パラメータ
# ThingSpeak設定
THINGSPEAK_CHANNEL_ID = ""     # ここにあなたのThingSpeakのチャネルIDを設定
THINGSPEAK_READ_API_KEY = ""   # ここにあなたのThingSpeakのRead APIキーを設定
THINGSPEAK_BASE_URL = "https://api.thingspeak.com"

# アラート閾値
TEMPERATURE_THRESHOLD = 28.0  # 温度閾値（℃）
HUMIDITY_THRESHOLD = 60.0     # 湿度閾値（%）

# Alexa設定
ALEXA_DEVICE_NAME = "リビングルーム"  # Alexaデバイス名を設定（例：リビングルーム）
ALEXA_CONTROL_PATH = "/path/to/alexa-remote-control.sh"  # alexa-remote-control.shのフルパス

# アラート間隔（秒）- 同じアラートを繰り返し送信しないための間隔
ALERT_INTERVAL = 1800  # 30分（秒単位）

# 最後のアラート時間を保存するファイルパス
LAST_ALERT_TIME_FILE = "/tmp/heatstroke_alert_last_time.txt"

def get_thingspeak_data():
    """
    ThingSpeakからデータを取得する関数（REST APIを使用）
    """
    try:
        url = f"{THINGSPEAK_BASE_URL}/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"
        params = {
            "api_key": THINGSPEAK_READ_API_KEY,
            "results": 1,
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        feeds = data.get("feeds")

        if feeds:
            latest = feeds[-1]
            temperature = latest.get("field1")  # field1が温度
            humidity = latest.get("field3")     # field3が湿度

            if temperature is None or humidity is None:
                logger.error("ThingSpeakからのデータに温度または湿度が含まれていません")
                return None, None

            return float(temperature), float(humidity)
        else:
            logger.error("ThingSpeakからのデータが空です")
    except Exception as e:
        logger.error(f"データ取得中にエラーが発生しました: {str(e)}")

    return None, None

def send_alexa_alert(temp, humidity):
    """
    Alexaでアラートを発話する関数
    """
    current_time = time.time()
    last_alert_time = get_last_alert_time()
    
    # 前回のアラートから設定時間以上経過しているか確認
    if current_time - last_alert_time < ALERT_INTERVAL:
        logger.info(f"前回のアラートから{ALERT_INTERVAL/60}分経過していないため、アラートをスキップします")
        last_time_str = datetime.fromtimestamp(last_alert_time).strftime('%Y-%m-%d %H:%M:%S')
        next_time_str = datetime.fromtimestamp(last_alert_time + ALERT_INTERVAL).strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"前回: {last_time_str}, 次回可能時間: {next_time_str}")
        return
    
    try:
        # alexa-remote-controlコマンドを使用してAlexaに発話させる
        message = f"室温が{int(temp)}度、湿度が{int(humidity)}パーセントです。熱中症に気を付けてください。"
        command = f'"{ALEXA_CONTROL_PATH}" -d "{ALEXA_DEVICE_NAME}" -e speak:"{message}"'
        
        logger.info(f"Alexaコマンドを実行: {command}")
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Alexaアラートの送信に成功しました")
            # アラート送信時間を保存
            save_last_alert_time(current_time)
        else:
            logger.error(f"Alexaアラートの送信に失敗しました: {result.stderr}")
    
    except Exception as e:
        logger.error(f"Alexaアラート送信中にエラーが発生しました: {str(e)}")

def check_and_alert():
    """
    温度と湿度を確認し、閾値を超えていればアラートを送信
    """
    temperature, humidity = get_thingspeak_data()
    
    if temperature is None or humidity is None:
        logger.warning("温度または湿度データが取得できませんでした")
        return
    
    logger.info(f"取得したデータ - 温度: {temperature}℃, 湿度: {humidity}%")
    
    # 閾値を超えているか確認
    if temperature >= TEMPERATURE_THRESHOLD and humidity >= HUMIDITY_THRESHOLD:
        logger.info(f"閾値を超えました - 温度: {temperature}℃ (閾値: {TEMPERATURE_THRESHOLD}℃), "
                   f"湿度: {humidity}% (閾値: {HUMIDITY_THRESHOLD}%)")
        send_alexa_alert(temperature, humidity)
    else:
        logger.info("閾値以下のため、アラートは送信しません")

def get_last_alert_time():
    """
    前回アラートを送信した時間を取得する関数
    """
    try:
        if os.path.exists(LAST_ALERT_TIME_FILE):
            with open(LAST_ALERT_TIME_FILE, 'r') as f:
                return float(f.read().strip())
        return 0
    except Exception as e:
        logger.error(f"前回のアラート時間の読み込みに失敗しました: {str(e)}")
        return 0

def save_last_alert_time(timestamp):
    """
    アラートを送信した時間を保存する関数
    """
    try:
        with open(LAST_ALERT_TIME_FILE, 'w') as f:
            f.write(str(timestamp))
        logger.info(f"アラート時間を保存しました: {datetime.fromtimestamp(timestamp)}")
    except Exception as e:
        logger.error(f"アラート時間の保存に失敗しました: {str(e)}")

def main():
    """
    メイン関数
    """
    logger.info("熱中症アラートプログラムを開始します")
    
    # 設定情報の確認
    if not THINGSPEAK_CHANNEL_ID or not THINGSPEAK_READ_API_KEY:
        logger.error("ThingSpeak設定が不完全です。THINGSPEAK_CHANNEL_IDとTHINGSPEAK_READ_API_KEYを設定してください。")
        return
    
    # 前回のアラート時間を確認
    last_time = get_last_alert_time()
    if last_time > 0:
        last_time_str = datetime.fromtimestamp(last_time).strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"前回のアラート時間: {last_time_str}")
    
    try:
        # 一回実行
        check_and_alert()
        logger.info("プログラムが正常に終了しました")
    except Exception as e:
        logger.error(f"予期せぬエラーが発生しました: {str(e)}")

if __name__ == "__main__":
    main()