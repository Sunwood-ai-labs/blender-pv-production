# Blender製品PV制作

[![QA](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml/badge.svg)](https://github.com/Sunwood-ai-labs/blender-pv-production/actions/workflows/qa.yml)

[English](README.md) · [公開ドキュメント](https://sunwood-ai-labs.github.io/blender-pv-production/ja/) · [バンガードの制作・検証記録](docs/vanguard.md) · [Codexメタスキル](skills/blender-pv-production/SKILL.md)

製品CADと参照元の演出指示から、Blenderで製品PVを作るためのCodexメタスキルです。制作に使ったツールと、仕上がりをどう確認したかを記録できます。

## 🎬 作例のスクリーンショット · バンガード r06

![バンガードr06の11.50秒。赤白の船体が暗い水面に浮かび、反射と航跡が見える。](examples/vanguard-r06/water-profile.webp)

<a href="examples/vanguard-r06/turbine-macro.webp"><img src="examples/vanguard-r06/turbine-macro.webp" width="48%" alt="4.20秒。注水口とタービンを70mmで撮影したマクロカット。"></a>
<a href="examples/vanguard-r06/wire-to-clay.webp"><img src="examples/vanguard-r06/wire-to-clay.webp" width="48%" alt="7.00秒。ワイプでワイヤー表示からクレイへ切り替わる途中。"></a>

完成した20秒のr06 MP4から3枚を抜き出しました。上は**11.50秒**の水上側面、下は**4.20秒**のタービンと**7.00秒**のワイヤーからクレイへの切り替えです。水面・航跡・タービンの動きはCGで表現しています。[全6カットと映像の評価](docs/ja/case.md)

| やりたいこと | 開く場所 |
| --- | --- |
| Codexに導入する | [メタスキルとQA台帳](skills/blender-pv-production/SKILL.md) |
| Blenderで試す | [元STLの取得から試写まで](https://sunwood-ai-labs.github.io/blender-pv-production/ja/guide.html) |
| 作例を見る | [6カット・独立評価・残った課題](docs/ja/case.md) |
| 何を再現できたか確かめる | [元CADの試写と完成MP4の再現検証](QA.md) |

## 🧭 メタスキルでできること

Codexで `$blender-pv-production` を呼び、製品名、使うCADの版、元投稿や参考映像、指定ツールと納品形式を渡します。スキルは各工程で使うツールと確認方法を指示します。

| 工程 | スキルがCodexに指示する作業 | 残るもの |
| --- | --- | --- |
| 指示をカットに落とす | 元投稿と承認済みの変更を、カット・秒数・合格条件へ落とす。改版でも合意したCADとカットの条件を引き継ぐ。 | カット表、[QA台帳](skills/blender-pv-production/assets/qa-inventory.template.json) |
| 試写から本番へ進む | シーン設定、撮影、照明、動き、レンダー、編集・音に指定ツールを割り当てる。代表カットを試写し、ツールの使用箇所や適用した手法を記録する。 | 試写フレーム、編集したMP4、ツールごとの使用根拠 |
| Dream Loopで改善する | 指定があれば書き出した映像を参照元と比較し、シーンや編集を実際に直す。再出力を見て再評価する。 | 完成MP4と結び付いた[比較・修正・再評価の記録](skills/blender-pv-production/references/dream-loop.md) |
| 納品前に検証する | 全カットと動作前後の連続フレームを確認し、MP4の長さ・フレーム数・デコード結果と台帳の根拠を照合する。 | [合格した条件、承認した変更、残った課題](skills/blender-pv-production/references/qa-checklist.md) |

バンガードの元制作では、[9件のうち5件はコードを実行し、4件は手法を適用](docs/vanguard.md#原文との整合)しました。[9件の使い分け](skills/blender-pv-production/references/blender-repositories.md)に、どの工程で何を使い、何を証拠に残すかを載せています。Dream Loopの評価は **5.7 → 5.8 → 6.2点**で、目標は **8点**でした。`pipeline/` は、バンガードで試写・編集・検証を再実行するためのコードです。

## 🎬 試写と本番

Blender 4.5.17、NVIDIA CUDA GPU、libassとlibx264が使えるFFmpeg、Python 3.11以上、uvが必要です。下のコマンドでバンガードr00の元STLを取得し、SHA-256を照合します。`4090` は使用するGPU名に合わせます。Georgiaがある環境では元映像と同じ書体を使います。

```sh
uv sync --locked
uv run --locked python pipeline/preview.py --gpu 4090
```

`build/run/preview` で全カットの照明、露出、構図を確認します。 [本番レンダー・編集・検証へ進む](https://sunwood-ai-labs.github.io/blender-pv-production/ja/guide.html#編集して検証する)

## 🧰 スキルの導入

`skills/blender-pv-production` をCodexのスキルディレクトリへコピーします。 [QAチェックリスト](skills/blender-pv-production/references/qa-checklist.md) · [dream-loopの評価手順](skills/blender-pv-production/references/dream-loop.md)

## 📄 ライセンス

制作コードはMITライセンスです。設計データは[製品リポジトリ](https://github.com/Sunwood-ai-labs/NEKONEKO-INDUSTRIES)から取得します。Gitには上に掲載した作例3枚を収録しています。元の参照動画、全フレーム、完成MP4、内部の検査用キャプチャはGitの管理外です。
