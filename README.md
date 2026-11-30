# はなまる先生 学習アプリ（オンライン家庭教師のフロント商品）

中学生が無料で使う学習アプリ。苦手な単元が見えたところで、オンライン家庭教師「はなまる先生」の無料ZOOM相談・公式LINEにつなぐ。

- 本番（生徒に配るURL）：https://arara-sensei.github.io/hanamaru-app/ （GitHub リポジトリ arara-sensei/hanamaru-app の main を GitHub Pages で公開。AI質問はここでは動かないので自動で隠れる）
- **正本は GitHub リポジトリ arara-sensei/hanamaru-app**（questions.json・index.html・この README.md）。2026-11-30 から一本化。Projects の online-tutor/ は控え（作業のあとに同じものを保存する）
- GitHub Actions：push のたびに questions.json の形式チェック（validate.yml）、毎週月曜9:17に相談フォームの項目チェック（form-check.yml。フォームを編集して事前入力がずれると失敗し、持ち主にメールが届く）
- Claude アーティファクト https://claude.ai/artifact/6RgkWHCqRJb53P8kFT3jZ2 は、AI質問を試すための確認用。2026-11-30 以降は更新しない（中身が古くなってよい）
- デザインは LP https://kyouinsaiyousiken.com/lp/hanamaru/ にそろえる：名前「はなまる先生」、フクロウ画像（owl.webp）、Zen Maru Gothic、生成り#FDF3E1・こげ茶#3E2215・レンガ#B5452A・黄#F7C948（影#C99A1E）・茶#6B3A26・線#EBD6B3、丸いピル型ボタン。夜はこげ茶の地（ダークモード対応）
- 話しかける相手は生徒本人（「キミ」）。保護者向けの「お子さん」は使わない
- 公式LINE（アプリ専用URL）：https://lin.ee/YH8KpOZ （LPは https://lin.ee/qdvgqNT 。同じアカウント @043pbstu で、流入経路を分けて数えるために別URLにしている）
- 無料ZOOM相談：Google フォームを事前入力して開く（entry.321914043 学年／903821102 教科／2034910438 困っていること／30419016 当日相談したいこと）。相談したいことの先頭に【アプリから】を付けて、アプリ経由の申込みを区別する
- 相談への案内：正答率60%未満だった単元の結果画面と、記録画面の苦手な単元。苦手がまだない人には、記録画面のいちばん下に目立たない文字リンクだけを置く
- 小さく表示するフクロウは文字なしの顔アイコン（owl-face.png・owl-face-96.png）。大きい表示だけ owl.webp
- AI質問（Claude にログインしている環境だけ表示）：扱いは要検討（2026-11-30 ユーザー）。いまは手を加えない。書いて答える記述問題も、AI採点が要るのでこの検討とあわせて決める
- 保護者向けの機能（学習報告など）は、いったん保留（2026-11-30 ユーザー）
- 利用状況の計測：index.html の CONFIG.cfBeacon に Cloudflare Web Analytics のトークンを入れると有効（Cookie なし・個人を特定しない）。トークンはユーザーが Cloudflare のアカウントで作る必要がある（未設定）

## 機能
- 初めて開いたときに学年を聞く。2回目からはホーム上部が小さくなり、今日の問題数（目標10問）・連続日数・はなまるの数と「続きから」が出る
- 単元別の演習（1回10問：未回答→まちがえた問題→そのほかの順）。社会は学年ではなく分野（地理・歴史・公民）で選ぶ
- テスト範囲モード：教科ごとに単元を複数えらんで20問（定期テスト対策）
- はなまる帳（記録画面）：集めたはなまるの数で6段階のバッジ（10・50・100・300・500・1000個）
- 問題の形式：4択（mc）・数値入力（num）・並べ替え（order）・読解（p に本文）
- はなまる復習：まちがえた問題を1日後・3日後・7日後に出し直す。続けて正解すると卒業
- 高校受験対策演習（g=0）、今日の1問（いちばん新しい追加日の問題から）、学習の記録、苦手な単元（のべ5回以上解いて正答率60%未満）
- 記録は端末のブラウザに保存。記録画面の「引き継ぎコード」で別の端末に移せる
- ホーム画面に追加できる（manifest.webmanifest・sw.js・icons/。GitHub Pages で有効）

## ファイル
- index.html … アプリ本体（冒頭の CONFIG に youtube／form／line。youtube はまだ空）
- questions.json … 問題データの正本（1問1行）
- qtool.py … validate／merge／count（`python3 qtool.py count questions.json` で目標に足りない単元が出る）
- check_form.py … 相談フォームとアプリの事前入力の項目が合っているかの確認
- manifest.webmanifest・sw.js・icons/・owl.webp・owl-face.png・owl-face-96.png
- .github/workflows/ … validate.yml（形式チェック）・form-check.yml（フォーム項目チェック）

## 1問の形式
共通：id（8桁16進・**一度付けたら変えない**。記録とはなまる復習は id で保存されている）、s 教科、g 学年1〜3（社会は1地理・2歴史・3公民、0は受験対策）、u 単元（units の一覧にある名前）、t 形式、q 問題文、e 解説、d 追加日、src 根拠（任意）、p 読解の本文（任意）、rv 見直し日（任意）
- mc：a 正解、w 誤答3つ
- num：a 正解の表記（半角。分数は約分した「1/2」）、alt ほかに正解とする表記、unit 単位
- order：a 正しい順の語句の配列（3語以上・同じ語句を2回使わない）、sep つなぎ文字（英語 " "、日本語 ""）
- fig（任意・どの形式にも付けられる）：図の SVG。`<svg viewBox="0 0 300 200" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" font-size="15">` で始める。文字は `<text fill="currentColor" stroke="none" text-anchor="middle">`。色は指定しない（夜の画面でも見えるように currentColor）。script・on〜属性・href・image は禁止、8000字まで

## 図の描き方（図形の単元は図つきが基本）
- 平面図形・空間図形・平行と合同・三角形と四角形・相似・円・三平方の定理は、必要な問題には必ず fig を付ける
- 角度や長さは、できるだけ数値どおりの形に描く（三角形は底辺と両端の角から頂点を計算する。見本は make_fig_batch.py の tri_by_angles）
- 頂点名・数値・x のラベルは線と重ならない位置に置く。見えない辺（立体の奥の辺）は点線 stroke-dasharray="5 5"
- 作ったら Playwright などで画像にして実際に見て、重なり・はみ出しを確認する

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

## 1回の作業手順（自動実行もこの手順。作業はリポジトリで行う）
1. add_repo で arara-sensei/hanamaru-app を追加して clone（または最新を pull）。開始時の questions.json を控えておく
2. `python3 qtool.py count questions.json` で、目標（1単元20問・受験対策は教科ごと40問）に足りない単元を優先して約500問を作る（作業単位ごとに作問・レビューの Agent を並行で動かしてよい）
3. batch.json に書き出し、正誤チェック1〜3
4. 結合の直前に git pull --rebase で最新を取り込み、`python3 qtool.py merge questions.json batch.json` → `python3 qtool.py validate questions.json 前の版.json` が OK になることを確認
5. 下の「作成ログ」に1行追記し、questions.json と README.md を commit して main に push（作者 arara-sensei <arara-sensei@users.noreply.github.com>）。push されると数分でアプリに反映される
6. 控えとして、Projects の online-tutor/questions.json と online-tutor/README.md にも同じものを project_write で保存

## 作成ログ
- 2026-11-30：第1弾の試作品。中学5教科216問＋入試対策30問＝246問
- 2026-11-30：デザインをLP（はなまる先生）にそろえ、公式LINE・無料ZOOM相談フォーム（事前入力つき）をつないだ
- 2026-11-30：評価（エンジニア・デザイナー・教育者）の指摘を全反映。固定 id 化、qtool.py、数値入力・並べ替え・読解の形式（+18問→264問）、はなまる復習、社会を分野別・単元を教科書の区分に、生徒向けの文言、相談の案内を2か所に、準備中の表示を整理、ダークモード、引き継ぎコード、ホーム画面追加（PWA）、【アプリから】の目印。既存246問を独立レビュー（NG2・修正7を反映：本初子午線、covered with、for study、経済特区、らしい、尊敬語、慣性の法則、単元の付け替え2）
- 2026-11-30：GitHub リポジトリ arara-sensei/hanamaru-app を作成し、GitHub Pages で本番公開（https://arara-sensei.github.io/hanamaru-app/ ）
- 2026-11-30：再評価の指摘を反映（保護者向けは保留）。図つき問題（fig）に対応し図形の見本10問（→274問）、新形式と図の28問を独立レビュー（NG0・修正1＋図の縮尺を修正）、初回の学年質問、2回目以降のホーム（目標10問・連続日数・続きから）、テスト範囲モード、はなまる帳、苦手判定を5回以上に、文字なしのフクロウアイコン、目立たない相談リンク、計測の口（Cloudflare Web Analytics・未設定）、正本を GitHub に一本化、フォーム項目の毎週チェック
