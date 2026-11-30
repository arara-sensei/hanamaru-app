#!/usr/bin/env python3
# 単語帳の初期データ（見本）。以後は qtool.py wmerge で追加する
import json, secrets
DECKS = {
 "英単語（中1）": {"lang": "en", "g": 1, "target": 400},
 "英単語（中2）": {"lang": "en", "g": 2, "target": 400},
 "英単語（中3）": {"lang": "en", "g": 3, "target": 400},
 "英熟語": {"lang": "en", "g": 0, "target": 150},
 "古文単語": {"lang": "kobun", "g": 0, "target": 150},
}
E1 = [  # (語, 品詞, 意味, 例文, 訳)
 ("family","名","家族","I have a big family.","私は大家族です。"),
 ("friend","名","友達","Ken is my friend.","ケンは私の友達です。"),
 ("school","名","学校","I go to school by bus.","私はバスで学校に行きます。"),
 ("teacher","名","先生、教師","Ms. Sato is our teacher.","佐藤先生は私たちの先生です。"),
 ("morning","名","朝、午前","I get up early in the morning.","私は朝早く起きます。"),
 ("library","名","図書館","Let's study in the library.","図書館で勉強しよう。"),
 ("country","名","国","Japan is a beautiful country.","日本は美しい国です。"),
 ("question","名","質問","May I ask a question?","質問してもいいですか。"),
 ("weekend","名","週末","What do you do on weekends?","週末は何をしますか。"),
 ("breakfast","名","朝食","I eat breakfast at seven.","私は7時に朝食を食べます。"),
 ("animal","名","動物","Do you like animals?","動物は好きですか。"),
 ("picture","名","絵、写真","Look at this picture.","この写真を見て。"),
 ("study","動","勉強する","I study English every day.","私は毎日英語を勉強します。"),
 ("practice","動","練習する","We practice soccer after school.","私たちは放課後サッカーを練習します。"),
 ("know","動","知っている","I know his name.","私は彼の名前を知っています。"),
 ("want","動","ほしい、望む","I want a new bike.","私は新しい自転車がほしい。"),
 ("help","動","手伝う、助ける","Can you help me?","手伝ってくれますか。"),
 ("live","動","住む","They live in Osaka.","彼らは大阪に住んでいます。"),
 ("write","動","書く","Please write your name here.","ここに名前を書いてください。"),
 ("speak","動","話す","She speaks English well.","彼女は英語を上手に話します。"),
 ("enjoy","動","楽しむ","We enjoyed the party.","私たちはパーティーを楽しみました。"),
 ("visit","動","訪れる","I visited my grandmother.","私は祖母を訪ねました。"),
 ("open","動","開ける","Open your textbook.","教科書を開きなさい。"),
 ("close","動","閉める","Please close the door.","ドアを閉めてください。"),
 ("busy","形","忙しい","I am busy today.","今日は忙しいです。"),
 ("hungry","形","おなかがすいた","I'm hungry.","おなかがすきました。"),
 ("famous","形","有名な","He is a famous singer.","彼は有名な歌手です。"),
 ("favorite","形","いちばん好きな","What is your favorite food?","いちばん好きな食べ物は何ですか。"),
 ("different","形","違う、異なる","Our ideas are different.","私たちの考えは違います。"),
 ("easy","形","簡単な","This question is easy.","この問題は簡単です。"),
 ("difficult","形","難しい","Math is difficult for me.","数学は私には難しい。"),
 ("interesting","形","おもしろい、興味深い","This book is interesting.","この本はおもしろい。"),
 ("tired","形","疲れた","I'm tired after practice.","練習のあとは疲れています。"),
 ("often","副","よく、しばしば","I often play tennis.","私はよくテニスをします。"),
 ("usually","副","ふだん、たいてい","I usually walk to school.","私はふだん歩いて学校へ行きます。"),
 ("sometimes","副","ときどき","I sometimes cook dinner.","私はときどき夕食を作ります。"),
 ("together","副","いっしょに","Let's go together.","いっしょに行こう。"),
 ("there","副","そこに、そこで","Look over there.","向こうを見て。"),
 ("before","前","〜の前に","Wash your hands before lunch.","昼食の前に手を洗いなさい。"),
 ("after","前","〜のあとに","I play games after dinner.","夕食のあとにゲームをします。"),
]
IDIOMS = [
 ("look at","熟","〜を見る","Look at the blackboard.","黒板を見なさい。"),
 ("look for","熟","〜をさがす","I'm looking for my key.","私はかぎをさがしています。"),
 ("get up","熟","起きる","I get up at six.","私は6時に起きます。"),
 ("go to bed","熟","寝る","I go to bed at ten.","私は10時に寝ます。"),
 ("a lot of","熟","たくさんの","He has a lot of books.","彼はたくさんの本を持っています。"),
 ("be good at","熟","〜が得意だ","She is good at swimming.","彼女は泳ぐのが得意です。"),
 ("be interested in","熟","〜に興味がある","I'm interested in history.","私は歴史に興味があります。"),
 ("take care of","熟","〜の世話をする","I take care of my dog.","私は犬の世話をします。"),
 ("for example","熟","たとえば","I like fruit, for example, apples.","私は果物、たとえばりんごが好きです。"),
 ("each other","熟","おたがい","We help each other.","私たちはおたがいに助け合います。"),
 ("be able to","熟","〜できる","I will be able to swim.","私は泳げるようになるでしょう。"),
 ("look forward to","熟","〜を楽しみに待つ","I'm looking forward to the trip.","私は旅行を楽しみにしています。"),
 ("at first","熟","最初は","At first, I was nervous.","最初は緊張していました。"),
 ("in front of","熟","〜の前に（場所）","There is a park in front of my house.","家の前に公園があります。"),
 ("on time","熟","時間どおりに","The bus came on time.","バスは時間どおりに来ました。"),
]
KOBUN = [  # (語, 品詞, 意味)
 ("あはれなり","形動","しみじみとした趣がある"),("をかし","形","趣がある、おもしろい"),("いと","副","とても"),
 ("うつくし","形","かわいらしい"),("つれづれなり","形動","することがなく退屈だ"),("ありがたし","形","めったにない"),
 ("あやし","形","不思議だ、身分が低い"),("いみじ","形","はなはだしい、すばらしい"),("おどろく","動","はっと気づく、目を覚ます"),
 ("かなし","形","いとしい、かわいい"),("げに","副","本当に"),("ゆかし","形","見たい、知りたい"),
 ("めでたし","形","すばらしい"),("やがて","副","そのまま、すぐに"),("わろし","形","よくない"),
 ("ののしる","動","大声で騒ぐ、評判になる"),("ことわり","名","道理"),("としごろ","名","長年"),
 ("いたづらなり","形動","むだだ"),("うし","形","つらい"),("おぼゆ","動","思われる"),
 ("さらなり","形動","言うまでもない"),("すさまじ","形","興ざめだ"),("つとめて","名","早朝、翌朝"),
 ("はづかし","形","（相手が立派で）気後れする"),("まもる","動","じっと見つめる"),("あさまし","形","驚きあきれる"),
 ("なかなか","副","かえって"),("ゐる","動","座る"),("かしこし","形","おそれ多い、すぐれている"),
]
words = []
def add(deck, items):
    for it in items:
        x = {"id": secrets.token_hex(4), "deck": deck, "w": it[0], "pos": it[1], "m": it[2], "d": "2026-11-30"}
        if len(it) > 3: x["ex"], x["exj"] = it[3], it[4]
        words.append(x)
add("英単語（中1）", E1); add("英熟語", IDIOMS); add("古文単語", KOBUN)
import importlib.util, sys
spec = importlib.util.spec_from_file_location("qt", "qtool.py"); qt = importlib.util.module_from_spec(spec); spec.loader.exec_module(qt)
qt.wdump({"version": "2026-11-30", "decks": DECKS, "words": words}, "words.json")
print(len(words))
