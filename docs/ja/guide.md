# 製品PVの制作と検証

## スキルを導入する

[公開リポジトリ](https://github.com/Sunwood-ai-labs/blender-pv-production)をクローンし、`skills/blender-pv-production` をCodexのスキルディレクトリにコピーします。改版ごとに制作指示、承認された変更、使用ツールを台帳に記録します。dream-loopを指定したら初回評価と修正後の再評価を完成MP4と結び付けます。

## バンガードの試写を作る

Blender 4.5.17、CUDA GPU、libassとlibx264が使えるFFmpeg、Python 3.11以上、uvを使います。下のコマンドで[版を固定したバンガードr00 STL](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES/blob/af5e2a2e5218802a871ff64665b84c5b1ca2a1cd/designs/nni-s02-vanguard/r00/exports/bath_boat_mk2.stl)を取得し、ハッシュを照合します。`4090` は使用するGPU名に合わせます。

```sh
uv sync --locked
uv run --locked python pipeline/preview.py --gpu 4090
```

`build/run/preview` の全カットを確認します。BlenderがPATHにない場合は、`--blender` に実行ファイルのパスを指定します。試写に使った検証済みCADは `build/run/assets` に保存されています。照明などの設定を変えた場合は新しい出力先を使います。

## 編集して検証する

```sh
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad build/run/assets/bath_boat_mk2.stl --out build/run --gpu 4090
uv run --locked python pipeline/audio.py --out build/run/audio
uv run --locked python pipeline/finish.py --frames build/run/frames --audio build/run/audio/mix.wav --out build/run/vanguard.mp4
uv run --locked python pipeline/media.py build/run/vanguard.mp4 --out build/run/review
```

コンタクトシートと実際の再生を確認します。デコード検査はMP4の仕様とフレーム間隔を照合します。承認済みのTailnet共有を使うときは、正確なHTTPSのMP4 URLを `--url` に渡すと、Rangeと読み戻したファイルの同一性を確認できます。
