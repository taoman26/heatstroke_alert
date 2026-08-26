#!/usr/bin/env python3

import requests
import logging
import logging.handlers
import subprocess

# ログ設定
try:
    # syslogハンドラーを使用してシステムログに出力
    syslog_handler = logging.handlers.SysLogHandler(address='/dev/log', facility=logging.handlers.SysLogHandler.LOG_LOCAL0)
    syslog_handler.setFormatter(logging.Formatter('rain_cloud_alert: %(levelname)s - %(message)s'))

    # コンソール出力用ハンドラー
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

    # ロガーの設定
    logger = logging.getLogger("RainCloudAlert")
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
    logger = logging.getLogger("RainCloudAlert")

# 設定パラメータ
# Yahoo! YOLP 気象情報API設定
YOLP_BASE_URL = "https://map.yahooapis.jp/weather/V1/place"
LATITUDE = 35.681236   # ここに監視したい地点の緯度を設定（ダミー値: 東京駅）
LONGITUDE = 139.767125  # ここに監視したい地点の経度を設定（ダミー値: 東京駅）
YOLP_APPID = "YOUR_APPID"      # ここにあなたのYahoo!デベロッパーネットワークのappidを設定

# Alexa設定
ALEXA_DEVICE_NAME = "リビングルーム"  # Alexaデバイス名を設定（例：リビングルーム）
ALEXA_CONTROL_PATH = "/path/to/alexa_remote_control.sh"  # alexa_remote_control.shのフルパス


def get_rainfall():
    """
    Yahoo! YOLP 気象情報APIから指定した緯度経度の降水強度（Rainfall）を取得する関数
    画像・地図タイル系のAPI（気象情報XML地図用など）は使用せず、JSON形式の気象情報APIのみを使用する
    """
    try:
        params = {
            # YOLPの座標指定は「経度,緯度」の順であることに注意
            "coordinates": f"{LONGITUDE},{LATITUDE}",
            "appid": YOLP_APPID,
            "output": "json",
        }
        response = requests.get(YOLP_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        # レスポンス構造: Feature[0].Property.WeatherList.Weather[] の中に
        # 観測値(Type="observation")と予測値(Type="forecast")が時系列で並んでいる
        features = data.get("Feature")
        if not features:
            logger.error("YOLPからのデータにFeatureが含まれていません")
            return None

        weather_list = features[0].get("Property", {}).get("WeatherList", {}).get("Weather")
        if not weather_list:
            logger.error("YOLPからのデータにWeatherListが含まれていません")
            return None

        # 先頭要素が最新の観測値（現在の降水強度）
        rainfall = weather_list[0].get("Rainfall")
        if rainfall is None:
            logger.error("YOLPからのデータにRainfallが含まれていません")
            return None

        return float(rainfall)

    except Exception as e:
        logger.error(f"データ取得中にエラーが発生しました: {str(e)}")
        return None


def judge_rainfall(rainfall):
    """
    降水強度（mm/h）から「雨雲接近」等の文字判定を行う関数

    0 mm/h            → "雨雲なし"
    0.1〜1 mm/h未満    → "雨雲接近"
    1〜10 mm/h未満     → "雨雲通過中"
    10 mm/h以上        → "強い雨（警戒）"
    """
    if rainfall <= 0:
        return "雨雲なし"
    elif rainfall < 1:
        return "雨雲接近"
    elif rainfall < 10:
        return "雨雲通過中"
    else:
        return "強い雨（警戒）"


def build_speech(judgement, rainfall):
    """
    判定結果と降水強度から、Alexaに発話させるメッセージを組み立てる関数
    """
    return f"{judgement}。現在の降水強度は{rainfall}ミリメートル毎時です。"


def send_alexa_alert(message):
    """
    Alexaでメッセージを発話する関数
    """
    try:
        # alexa-remote-controlコマンドを使用してAlexaに発話させる
        command = f'"{ALEXA_CONTROL_PATH}" -d "{ALEXA_DEVICE_NAME}" -e speak:"{message}"'

        logger.info(f"Alexaコマンドを実行: {command}")
        result = subprocess.run(command, shell=True, capture_output=True, text=True)

        if result.returncode == 0:
            logger.info("Alexaアラートの送信に成功しました")
        else:
            logger.error(f"Alexaアラートの送信に失敗しました: {result.stderr}")

    except Exception as e:
        logger.error(f"Alexaアラート送信中にエラーが発生しました: {str(e)}")


def main():
    """
    メイン関数
    降水強度を取得し、文字判定と発話内容を標準出力に表示したうえでAlexaに発話させる
    """
    logger.info("雨雲接近アラートプログラムを開始します")

    # 設定情報の確認
    if not YOLP_APPID or YOLP_APPID == "YOUR_APPID":
        logger.error("YOLP設定が不完全です。YOLP_APPIDを設定してください。")
        return

    rainfall = get_rainfall()
    if rainfall is None:
        logger.warning("降水強度データが取得できませんでした")
        return

    judgement = judge_rainfall(rainfall)
    speech = build_speech(judgement, rainfall)

    # 要件どおり、判定結果の文字列・降水強度の数値・発話内容を標準出力に表示
    print(f"判定結果: {judgement}")
    print(f"降水強度: {rainfall} mm/h")
    print(f"発話内容: {speech}")

    # Alexaへの発話は「雨雲接近」の場合のみ行う。それ以外はログ出力のみ（他プログラムと同様）
    if judgement == "雨雲接近":
        send_alexa_alert(speech)
    else:
        logger.info(f"「雨雲接近」ではないため、Alexaへの発話は行いません（判定結果: {judgement}）")


if __name__ == "__main__":
    main()
