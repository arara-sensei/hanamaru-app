# はなまる先生 学習アプリ（オンライン家庭教師のフロント商品）

中学生が無料で使う学習アプリ。苦手な単元が見えたところで、オンライン家庭教師「はなまる先生」の無料ZOOM相談・公式LINEにつなぐ。

- 本番（生徒に配るURL）：https://arara-sensei.github.io/hanamaru-app/ （GitHub リポジトリ arara-sensei/hanamaru-app の main を GitHub Pages で公開。push のたびに GitHub Actions で questions.json の形式チェック。AI質問はここでは動かないので自動で隠れる）
- 試作・確認用：Claude アーティファクト https://claude.ai/artifact/6RgkWHCqRJb53P8kFT3jZ2 （slug 2bf00a67-5176-4f1a-930c-cae44e5cf619、sample 能力＝AI質問を宣言済み）
- 画面（index.html など）を変えたときは、GitHub に push し、アーティファクトにも publish_files する。問題データの正本は Projects の online-tutor/questions.json（自動追加の予定タスクが毎日4:13にここを更新し、GitHub とアーティファクトの両方に反映）
- デザインは LP https://kyouinsaiyousiken.com/lp/hanamaru/ にそろえる：名前「はなまる先生」、フクロウ画像（owl.webp）、Zen Maru Gothic、生成り#FDF3E1・こげ茶#3E2215・レンガ#B5452A・黄#F7C948（影#C99A1E）・茶#6B3A26・線#EBD6B3、丸いピル型ボタン。夜はこげ茶の地（ダークモード対応）
- 話しかける相手は生徒本人（「キミ」）。保護者向けの「お子さん」は使わない
- 公式LINE（アプリ専用URL）：https://lin.ee/YH8KpOZ （LPは https://lin.ee/qdvgqNT 。同じアカウント @043pbstu で、流入経路を分けて数えるために別URLにしている）
- 無料ZOOM相談：Google フォームを事前入力して開く（entry.321914043 学年／903821102 教科／2034910438 困っていること／30419016 当日相談したいこと）。相談したいことの先頭に【アプリから】を付けて、アプリ経由の申込みを区別する
- 相談への案内は2か所だけ：正答率60%未満だった単元の結果画面と、記録画面の苦手な単元。ほかの画面には出さない
- AI質問（Claude にログインしている環境だけ表示）：扱いは要検討（2026-11-30 ユーザー）。いまは手を加えない

## 機能
- 単元別の演習（1回10問：未回答→まちがえた問題→そのほかの順）。社会は学年ではなく分野（地理・歴史・公民）で選ぶ
- 問題の形式：4択（mc）・数値入力（num）・並べ替え（order）・読解（p に本文）
- はなまる復習：まちがえた問題を1日後・3日後・7日後に出し直す。続けて正解すると卒業
- 高校受験対策演習（g=0）、今日の1問（いちばん新しい追加日の問題から）、学習の記録、苦手な単元（3問以上解いて正答率60%未満）
- 記録は端末のブラウザに保存。記録画面の「引き継ぎコード」で別の端末に移せる
- ホーム画面に追加できる（manifest.webmanifest・sw.js・icons/。GitHub Pages で有効）

## ファイル
- index.html … アプリ本体（冒頭の CONFIG に youtube／form／line。youtube はまだ空）
- questions.json … 問題データの正本（1問1行）
- qtool.py … validate／merge／count（`python3 qtool.py count questions.json` で目標に足りない単元が出る）
- manifest.webmanifest・sw.js・icons/・owl.webp・owl-96.webp

## 1問の形式
共通：id（8桁16進・**一度付けたら変えない**。記録とはなまる復習は id で保存されている）、s 教科、g 学年1〜3（社会は1地理・2歴史・3公民、0は受験対策）、u 単元（units の一覧にある名前）、t 形式、q 問題文、e 解説、d 追加日、src 根拠（任意）、p 読解の本文（任意）、rv 見直し日（任意）
- mc：a 正解、w 誤答3つ
- num：a 正解の表記（半角。分数は約分した「1/2」）、alt ほかに正解とする表記、unit 単位
- order：a 正しい順の語句の配列（3語以上・同じ語句を2回使わない）、sep つなぎ文字（英語 " "、日本語 ""）

## 問題づくりのルール
1. すべてオリジナル。教科書・問題集・入試問題の文をそのまま使わない。読解の本文も自作（歌詞・詩・小説の引用はしない。1929年より前の古典は可）
2. 確実な事実だけ。年号・条文・数値・最近変わりうる制度は Web で確かめる
3. 計算・数値入力の問題は必ず Python で検算する
4. 4択の誤答は「明確に誤り」なものだけ。言い換え・上位/下位概念・条件次第で正しくなるもの・別の正しい言い方は誤答にしない（例：covered by/in snow は正しいので誤答にしない）
5. 並べ替えは、並びが1通りにしか決まらないものだけ（副詞の位置などで2通りできるものは作らない）
6. 1単元の目標は20問。形式の目安：数学・理科は num を3〜4割、英語は order を2〜3割、国語「説明的文章」「文学的文章」「論説文」と英語「長文読解」は本文つき（1本文に2〜3問）
7. 中学生に話しかける口調。解説は1〜2文で、なぜそうなるかを書く

## 正誤チェック（必須）
1. 自己点検（1問ずつ。答えが1つに決まるか、誤答が明確に誤りか）
2. 独立レビュー：作った経緯を知らない Agent（general-purpose）に、batch.json の全問を「正解は正しいか／ほかに正解になりうる選択肢・並びはないか／問題文があいまいでないか／解説に誤りはないか」で判定させる。NG は直して再レビューか捨てる。迷ったら捨てる
3. rv のない既存問題を古い順に100問、同じレビューにかけ、見直した問題に rv を付ける

## 1回の作業手順（自動実行もこの手順）
1. Projects ツールで online-tutor/ の questions.json・qtool.py・README.md を読んで作業フォルダに保存
2. `python3 qtool.py count questions.json` で、目標（1単元20問・受験対策は教科ごと40問）に足りない単元を優先して約500問を作る（作業単位ごとに作問・レビューの Agent を並行で動かしてよい）
3. batch.json に書き出し、正誤チェック1〜3
4. 結合の直前に online-tutor/questions.json をもう一度 project_read して最新で上書きしてから、`python3 qtool.py merge questions.json batch.json` → `python3 qtool.py validate questions.json 前の版.json` が OK になることを確認
5. Projects ツールで online-tutor/questions.json を上書き保存
6. アプリに反映：アーティファクト（slug 上記）に publish_files（mode patch、questions.json のみ）。GitHub の arara-sensei/hanamaru-app にアクセスできるときは、そちらにも questions.json を push
7. 下の「作成ログ」に1行追記して README.md を保存

## 作成ログ
- 2026-11-30：第1弾の試作品。中学5教科216問＋入試対策30問＝246問
- 2026-11-30：デザインをLP（はなまる先生）にそろえ、公式LINE・無料ZOOM相談フォーム（事前入力つき）をつないだ
- 2026-11-30：評価（エンジニア・デザイナー・教育者）の指摘を全反映。固定 id 化、qtool.py、数値入力・並べ替え・読解の形式（+18問→264問）、はなまる復習、社会を分野別・単元を教科書の区分に、生徒向けの文言、相談の案内を2か所に、準備中の表示を整理、ダークモード、引き継ぎコード、ホーム画面追加（PWA）、【アプリから】の目印。既存246問を独立レビュー（NG2・修正7を反映：本初子午線、covered with、for study、経済特区、らしい、尊敬語、慣性の法則、単元の付け替え2）
- 2026-11-30：GitHub リポジトリ arara-sensei/hanamaru-app を作成し、GitHub Pages で本番公開（https://arara-sensei.github.io/hanamaru-app/ ）
