# 元のBlender事例で紹介された9件

[元投稿](https://x.com/theozguratillay/status/2128761222312947777)と[制作指示文](https://x.com/theozguratillay/status/2128761223244136691)を作業の参考にする。9件は役割が重なるため、個別の寄与が確認できる工程に割り当てる。使用前に対象バージョンとBlenderの互換性、実行するコード、成果物へ渡すデータを確認する。

| リポジトリ | 担当の例 | 記録する根拠 |
| --- | --- | --- |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | 製品CADの部品・寸法検査、必要なシーン操作 | 操作ログ、対象の部品、使用したシーン |
| [blenderwright](https://github.com/HoldMyBeer-gg/blenderwright) | シーン設定、フレーム範囲の設定と読み戻し | 操作前後の値、利用したハンドラーや接続経路 |
| [arjun988 / Blender Skills](https://github.com/arjun988/blender-skills) | 撮影・照明の方針 | 採用したカメラ設定と該当カット |
| [EL4CTEO / Blender Agent Skills](https://github.com/EL4CTEO/blender-skills) | ターンテーブル、3灯の基準試写 | 実行したレシピと基準画像、比較した点 |
| [RobLe3 / cc-blender-skill](https://github.com/RobLe3/cc-blender-skill) | 色、コントラスト、コンポジット | 採用した処理と比較画像 |
| [Animation Direction](https://github.com/DisturbedMediaGroup/claude-animation-skill) | フォーカス・カメラの時間設計、カットとキュー | 秒からフレームへの変換結果、実際のカット |
| [mromidev / Claude Blender Skills](https://github.com/mromidev/claude-blender-skills) | GPUレンダー、ノイズと再開条件 | レンダー設定、ログ、フレーム範囲 |
| [ESCAPEMENT](https://github.com/Leonxlnx/escapement) | 露出チェック、編集キューや音の整合 | 試写と最終版の測定結果、例外があれば理由 |
| [dream-loop](https://github.com/achimala/dream-loop) | 参照と比較し、差分を直して再確認 | 採用した比較手順と最終カット、前後画像 |

一つのMCPに統合する必要はない。使う連携経路は、直接のアドオン呼び出し、MCP接続、公式スクリプト、手法の移植を区別して書く。ネットワーク接続、外部生成、公開使用など既存の権限を要する操作は、新たな利用権限がある場合に行う。
