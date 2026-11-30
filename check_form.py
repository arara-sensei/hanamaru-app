#!/usr/bin/env python3
"""無料ZOOM相談フォームの項目が、アプリの事前入力（index.html の FORM・FORM_GRADES・FORM_SUBJ・FORM_WORRY）と
合っているかを確かめる。フォームを編集して項目の番号や選択肢が変わると、事前入力が黙って外れるため。
  python3 check_form.py   … OK なら終了コード0、ずれがあれば内容を表示して1
GitHub Actions で毎週実行し、失敗するとリポジトリの持ち主にメールで知らせが届く。"""
import json, re, sys, urllib.request

html = open("index.html", encoding="utf-8").read()
form_url = re.search(r'form:\s*"([^"]+)"', html).group(1)
entries = dict(re.findall(r'(\w+):\s*"entry\.(\d+)"', re.search(r"const FORM = \{(.*?)\};", html).group(1)))
grades = json.loads(re.search(r"const FORM_GRADES = (\[.*?\]);", html).group(1))
subj = list(json.loads("{" + re.sub(r"(\w+):", r'"\1":', re.search(r"const FORM_SUBJ = \{(.*?)\};", html).group(1)) + "}").values())
worry = json.loads(re.search(r"const FORM_WORRY = (\[.*?\]);", html).group(1))

req = urllib.request.Request(form_url, headers={"User-Agent": "Mozilla/5.0"})
page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
data = json.loads(re.search(r"FB_PUBLIC_LOAD_DATA_ = (.*?);</script>", page, re.S).group(1))
items = {}
for it in data[1][1]:
    if it[4]:
        ent = it[4][0]
        items[str(ent[0])] = [o[0] for o in (ent[1] or []) if o and o[0]]

errs = []
for name, eid in entries.items():
    if eid not in items:
        errs.append(f"項目 {name}（entry.{eid}）がフォームにありません")
for name, want in (("grade", grades), ("subj", subj), ("worry", worry)):
    eid = entries.get(name)
    if eid in items:
        miss = [w for w in want if w not in items[eid]]
        if miss:
            errs.append(f"項目 {name} の選択肢がフォームと違います: {miss}")
for e in errs:
    print("NG", e)
print("OK フォームとアプリの事前入力は一致しています" if not errs else f"{len(errs)} 件のずれ")
sys.exit(1 if errs else 0)
