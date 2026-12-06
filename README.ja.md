# Blender製品PV制作

[![QA](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml/badge.svg)](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml)

[English](README.md) · [公開ドキュメント](https://sunwood-ai-labs.github.io/blender-pv-production/ja/) · [バンガードの制作・検証記録](docs/vanguard.md) · [Codexメタスキル](skills/blender-pv-production/SKILL.md)

参照元の指示から20秒の製品PVを制作し、使ったツールと実際に確認した映像を記録します。バンガードの作例には、水面を航走する船体、回転するタービン、ワイヤーからクレイ、完成形へ切り替わるカット、コードで作った音楽が含まれます。

| やりたいこと | 開く場所 |
| --- | --- |
| Codexに導入する | [メタスキルとQA台帳](skills/blender-pv-production/SKILL.md) |
| Blenderで試す | [元STLの取得から試写まで](https://sunwood-ai-labs.github.io/blender-pv-production/ja/guide.html) |
| 作例を見る | [6カット・独立評価・残った課題](docs/ja/case.md) |
| 何を再現できたか確かめる | [元CADの試写と完成MP4の再現検証](QA.md) |

## 🧭 メタスキルでできること

元投稿とユーザーが承認した変更をカット表・制作設定・QA台帳につなぎます。dream-loopの改善を指定した場合は初回評価、実際の修正、再評価を行い、完成ファイルと結び付けます。`pipeline/` のPythonコードはバンガード専用の再実行例です。

## 🎬 試写と本番

Blender 4.5.17、NVIDIA CUDA GPU、libassとlibx264が使えるFFmpeg、Python 3.11以上、uvが必要です。下のコマンドでバンガードr00の元STLを取得し、SHA-256を照合します。`4090` は使用するGPU名に合わせます。Georgiaがある環境では元映像と同じ書体を使います。

```sh
uv sync --locked
uv run --locked python pipeline/fetch_cad.py
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad build/assets/bath_boat_mk2.stl --out build/run --gpu 4090 --preview
```

`build/run/preview` で全カットの照明、露出、構図を確認します。照明やカメラを変えた場合は新しい出力先を使います。同じ設定で中断から再開する場合は完了済みの本番フレームを再利用できます。`--start` と `--end` で範囲を指定するときはフレーム0を起点とし、終了番号は範囲に含めません。

```sh
blender -b --factory-startup --python-exit-code 1 -P pipeline/render.py -- --cad build/assets/bath_boat_mk2.stl --out build/run --gpu 4090
uv run --locked python pipeline/audio.py --out build/run/audio
uv run --locked python pipeline/finish.py --frames build/run/frames --audio build/run/audio/mix.wav --out build/run/vanguard.mp4
uv run --locked python pipeline/media.py build/run/vanguard.mp4 --out build/run/review
```

最後のコマンドで全編をデコードし、仕様・代表画・動作の比較画像を保存します。共有する場合は承認済みのTailnet HTTPSのMP4 URLを `--url` で指定し、Rangeと同一ハッシュを確認します。映像の見え方とブラウザーでの再生は別途確認します。

## 🧰 スキルの導入

`skills/blender-pv-production` をCodexのスキルディレクトリへコピーします。 [QAチェックリスト](skills/blender-pv-production/references/qa-checklist.md) · [dream-loopの評価手順](skills/blender-pv-production/references/dream-loop.md)

## 📄 ライセンス

制作コードはMITライセンス。設計データは上記の元リポジトリから取得します。参照動画、レンダー済みフレーム、完成MP4、検査用キャプチャはGitの管理外です。
