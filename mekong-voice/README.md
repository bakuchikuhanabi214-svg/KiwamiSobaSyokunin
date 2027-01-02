# セリフ音声18本の作り方

声：船頭＝VOICEVOX:青山龍星 ／ 青年＝VOICEVOX:玄野武宏

## クレジット（必須）
ゲームや動画で使うときは、見える場所に次の2つを書く。
- VOICEVOX:青山龍星
- VOICEVOX:玄野武宏

利用規約：https://voicevox.hiroshiba.jp/ （キャラクターごとの規約もここから確認）

## 中身
- 01.mp3〜18.mp3：24kHz・モノラル・56kbps
- voice.json：セリフの文字をキーにした一覧（soba_voice.bin の voice.json と同じ形式）
  - k：ファイル名の番号（"01"→01.mp3）
  - d：長さ（秒）
  - v：口の動き [[開始秒, 口の形], ...]。aa / ee / uu / oo / pp（閉じる）/ ""（力を抜く）
- make_voice.py：作るのに使ったプログラム（読み・速さ・高さ・抑揚の設定入り）

表示する文字を変えるときは、voice.json のキーも同じ文字に変える。1文字でも違うと声が見つからない。

## 道具の入手先（Linux x64・Python 3.10以上）
| 道具 | 版 | 入手先 |
|---|---|---|
| VOICEVOX CORE | 0.16.4 | https://github.com/VOICEVOX/voicevox_core/releases/tag/0.16.4 |
| VOICEVOX ONNX Runtime | 1.17.3 | https://github.com/VOICEVOX/onnxruntime-builder/releases/tag/voicevox_onnxruntime-1.17.3 |
| 声のデータ 4.vvm / 10.vvm / 15.vvm | 0.16.3 | https://github.com/VOICEVOX/voicevox_vvm/tree/0.16.3/vvms |
| 読みの辞書 | pyopenjtalk-plus 0.4.1.post11 | https://pypi.org/project/pyopenjtalk-plus/ |
| ffmpeg | 普通の版でよい | https://ffmpeg.org/ |

声のデータは main（最新）ではなく 0.16.3 を使う。最新は CORE 0.16.4 で読めなかった。

## 準備
```
mkdir vv && cd vv
W=voicevox_core-0.16.4-cp310-abi3-manylinux_2_34_x86_64.whl
curl -LO https://github.com/VOICEVOX/voicevox_core/releases/download/0.16.4/$W
pip install $W numpy
mkdir ort dic
curl -L https://github.com/VOICEVOX/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-linux-x64-1.17.3.tgz | tar xz -C ort
for n in 4 10 15; do curl -LO https://raw.githubusercontent.com/VOICEVOX/voicevox_vvm/0.16.3/vvms/$n.vvm; done
pip download pyopenjtalk-plus==0.4.1.post11 --no-deps
unzip pyopenjtalk_plus*.whl -d dic
```

## 作る
```
VV=vvフォルダの場所 python3 make_voice.py
```
1. 読みとアクセントを1行ずつ指定して合成（' がアクセントの位置、_ は息だけの音）
2. 長すぎる間を 0.28秒（17番だけ0.45秒）までに詰める
3. 音量をそろえて mp3 にする
4. 合成に使った音の長さから口の動きを作る

直すときは make_voice.py の L の行を変える。数字は左から 声の種類・速さ・高さ・抑揚。
