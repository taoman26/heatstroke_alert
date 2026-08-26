# 雨雲接近アラートシステム

このプログラムは、Yahoo! YOLP 気象情報APIから指定した緯度経度の降水強度（Rainfall）を取得し、雨雲の接近状況を判定してAlexaを使ってアラートを発話します。

## 必要条件

- Python 3.6以上
- `requests`ライブラリ
- Yahoo!デベロッパーネットワークのアプリケーションID（appid）
- `alexa-remote-control`が適切にセットアップされていること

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

3. Yahoo!デベロッパーネットワークでアプリケーションIDを取得します：

- https://e.developer.yahoo.co.jp/register にアクセスし、アプリケーションを登録してappidを取得してください。

## 設定方法

`rain_cloud_alert.py`ファイルを開き、以下の設定パラメータを編集してください：

1. 監視地点・appid設定：
   ```python
   LATITUDE = 35.681236    # 監視したい地点の緯度
   LONGITUDE = 139.767125  # 監視したい地点の経度
   YOLP_APPID = "あなたのappid"
   ```

2. Alexa設定：
   ```python
   ALEXA_DEVICE_NAME = "あなたのAlexaデバイス名"  # 例："リビングルーム"
   ALEXA_CONTROL_PATH = "/path/to/alexa-remote-control.sh"  # alexa-remote-control.shのフルパス
   ```

## 判定ロジック

取得した降水強度（mm/h）に応じて、以下のとおり文字判定を行います。

| 降水強度 | 判定結果 |
| --- | --- |
| 0 mm/h | 雨雲なし |
| 0.1〜1 mm/h未満 | 雨雲接近 |
| 1〜10 mm/h未満 | 雨雲通過中 |
| 10 mm/h以上 | 強い雨（警戒） |

Alexaへの発話は「雨雲接近」と判定された場合のみ行われます。それ以外の判定結果（雨雲なし／雨雲通過中／強い雨（警戒）)の場合は、他のアラートプログラムと同様にログへの出力のみとなります。

## 使用方法

プログラムを実行するには以下のコマンドを使用します：

```bash
python3 rain_cloud_alert.py
```

実行すると、判定結果の文字列・降水強度の数値・発話内容が標準出力に表示されます。

```
判定結果: 雨雲接近
降水強度: 0.5 mm/h
発話内容: 雨雲接近。現在の降水強度は0.5ミリメートル毎時です。
```

定期的に実行させたい場合は、cronを使用して設定することができます：

```bash
# 10分ごとに実行する例
crontab -e
```

そして以下の行を追加：

```
*/10 * * * * cd /home/あなたのパス/git/heatstroke_alert && python3 rain_cloud_alert.py
```

## ログ

プログラムの実行ログはシステムログ(`/var/log/syslog`または`/var/log/messages`)に出力されます。ログを確認するには次のコマンドを使用します：

```bash
# Ubuntuなどのシステムの場合
grep "rain_cloud_alert" /var/log/syslog

# CentOSなどのシステムの場合
grep "rain_cloud_alert" /var/log/messages
```

標準出力にも同時にログが表示されます。

## 注意点

- 画像や地図タイルを返すAPI（気象情報XML地図用など）は使用していません。JSON形式の気象情報APIのみを利用します。
- YOLPの`coordinates`パラメータは「経度,緯度」の順で指定する必要があります（本プログラムでは内部で変換して送信しています）。
- Alexaが発話するのは「雨雲接近」と判定された場合のみです。

## alexa-remote-controlについて

- このプログラムでは `alexa-remote-control.sh` スクリプトを使用します。
- 環境によってパスが異なるため、`ALEXA_CONTROL_PATH` 変数にフルパスを設定する必要があります。
- 例: `/home/username/alexa-remote-control/alexa-remote-control.sh`
- alexa-remote-controlが正しく設定されていないと、Alexaでのアナウンスが失敗します。
