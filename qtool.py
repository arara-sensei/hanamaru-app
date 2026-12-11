#!/usr/bin/env python3
"""はなまる先生 学習アプリ：問題データの道具

  python3 qtool.py validate questions.json [前の版.json]   … 形式チェック（前の版を渡すと id の消失・変更もチェック）
  python3 qtool.py merge questions.json batch.json         … 新しい問題を結合（id・追加日は自動）
  python3 qtool.py count questions.json                    … 単元×難易度ごとの問題数と不足
  python3 qtool.py wvalidate words.json                    … 単語帳の形式チェック
  python3 qtool.py wmerge words.json wbatch.json           … 単語を結合（id・追加日は自動）
  python3 qtool.py wcount words.json                       … 単語帳ごとの数と不足
  python3 qtool.py build _site                             … 公開用のサイトを作る（教科ごとに分けたデータ・図解は別ファイル）

1問の形式（t で種類を分ける）
  共通: id(8桁16進・固定), s(教科), g(学年1〜3／社会は分野1地理・2歴史・3公民／0は受験対策),
        u(単元), lv(難易度 1基礎・2標準・3応用), t, q(問題文), e(解説), d(追加日), src(根拠・任意), p(読解の本文・任意), rv(見直し日・任意)
  t="mc"    4択      a(正解), w([誤答3])
  t="num"   数値入力 a(正解の表記), alt([ほかに正解とする表記]・任意), unit(答えの単位・任意)
  t="listen" リスニング audio(読み上げる英文。会話は「A: … B: …」で1行ずつ改行) a(正解) w([誤答3])  ※問題文 q は日本語の設問
  t="order" 並べ替え a([正しい順の語句])、sep(つなぎ文字 英語は" " 日本語は"")、w は使わない
  fig（任意）: 図の SVG 文字列。<svg viewBox="0 0 300 H" … fill="none" stroke="currentColor"> で始め、
        文字は <text fill="currentColor" stroke="none">。script・on〜属性・href・外部画像は禁止
"""
import json, sys, secrets, datetime, re, collections

KINDS = {"mc", "num", "order", "listen"}
SUBJ = ["数学", "国語", "理科", "社会", "英語"]
TARGETS = {"濃": 40, "中": 25, "薄": 15}  # 単元の重さ（questions.json の weights）ごとの、1難易度あたりの目安（濃い単元は 基礎・標準・応用 各40＝120問）
EXAM_TARGET = {2: 100, 3: 100}  # 受験対策は教科ごとに 標準100・応用100


def load(p):
    return json.load(open(p, encoding="utf-8"))


def dump(d, p):
    # 1問1行で保存（差分が見やすいように）
    qs = d["questions"]
    head = {k: v for k, v in d.items() if k != "questions"}
    s = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    s += ',\n "questions": [\n' + ",\n".join(json.dumps(q, ensure_ascii=False) for q in qs) + "\n ]\n}\n"
    open(p, "w", encoding="utf-8").write(s)


def check_q(q, units):
    e = []
    for k in ("id", "s", "g", "u", "lv", "t", "q", "e", "a"):
        if k not in q or q[k] in ("", None):
            e.append(f"{k} がない")
    if e:
        return e
    if not re.fullmatch(r"[0-9a-f]{8}", q["id"]): e.append("id の形式")
    if q["lv"] not in (1, 2, 3): e.append("lv は 1・2・3")
    if q["s"] not in SUBJ: e.append("教科名")
    if q["g"] == 0:
        if q["u"] != "受験対策": e.append("g=0 は u='受験対策'")
    elif q["u"] not in units[q["s"]][str(q["g"])]:
        e.append(f"単元が一覧にない: {q['u']}")
    t = q["t"]
    if t not in KINDS: e.append("t の種類")
    if t == "mc":
        w = q.get("w")
        if not (isinstance(w, list) and len(w) == 3 and len(set(w)) == 3 and q["a"] not in w and all(w)):
            e.append("mc の誤答は重複のない3つ・正解と別")
    if t == "listen":
        w = q.get("w")
        if not q.get("audio"): e.append("listen に audio がない")
        if not (isinstance(w, list) and len(w) == 3 and len(set(w)) == 3 and q["a"] not in w): e.append("listen の誤答は3つ")
    if t == "num":
        if not isinstance(q["a"], str): e.append("num の a は文字列")
        if "w" in q: e.append("num に w は不要")
    if t == "order":
        if not (isinstance(q["a"], list) and len(q["a"]) >= 3): e.append("order の a は3語以上の配列")
        if len(set(q["a"])) != len(q["a"]): e.append("order の語句が重複（並びが一つに決まらない）")
        if "sep" not in q: e.append("order に sep がない")
    for k in ("fig", "ef"):
        f = q.get(k)
        if f is None: continue
        if not (isinstance(f, str) and f.startswith("<svg") and f.rstrip().endswith("</svg>")): e.append(f"{k} は <svg>…</svg>")
        elif re.search(r"<script|\son\w+\s*=|href|<image|<foreignObject|javascript:|<style", f, re.I): e.append(f"{k} に使えない要素・属性")
        elif len(f) > 12000: e.append(f"{k} が大きすぎる（12000字まで）")
    return e


def validate(p, prev=None):
    d = load(p)
    errs = []
    ids = collections.Counter(q.get("id") for q in d["questions"])
    errs += [f"id 重複 {i}" for i, n in ids.items() if n > 1]
    keyset = collections.Counter((q["s"], json.dumps(q["q"], ensure_ascii=False), q.get("p", "")) for q in d["questions"])
    errs += [f"問題文の重複 {k[0]} {k[1][:30]}" for k, n in keyset.items() if n > 1]
    for q in d["questions"]:
        for m in check_q(q, d["units"]):
            errs.append(f"{q.get('id')} {m}")
    for n in d.get("notes", []):
        if not (n.get("s") in SUBJ and n.get("u") in d["units"][n["s"]].get(str(n.get("g")), [])): errs.append(f"要点カードの単元が一覧にない {n.get('s')} {n.get('g')} {n.get('u')}")
        if not (isinstance(n.get("pts"), list) and 2 <= len(n["pts"]) <= 8): errs.append(f"要点カード pts {n.get('u')}")
        f = n.get("svg", "")
        if not (f.startswith("<svg") and f.rstrip().endswith("</svg>")) or re.search(r"<script|\son\w+\s*=|href|<image|<foreignObject|javascript:|<style", f, re.I): errs.append(f"要点カード svg {n.get('u')}")
    if prev:
        old = {q["id"]: q for q in load(prev)["questions"]}
        new = {q["id"]: q for q in d["questions"]}
        gone = set(old) - set(new)
        if len(gone) > max(10, len(old) * 0.05):
            errs.append(f"id が {len(gone)} 件消えている（付け直していないか確認）")
    for x in errs:
        print("NG", x)
    print("OK" if not errs else f"{len(errs)} 件のエラー", f"（{len(d['questions'])}問）")
    return not errs


def merge(p, b):
    d = load(p)
    batch = load(b)
    batch = batch["questions"] if isinstance(batch, dict) else batch
    ids = {q["id"] for q in d["questions"]}
    keys = {(q["s"], json.dumps(q["q"], ensure_ascii=False), q.get("p", "")) for q in d["questions"]}
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
    add, rej = 0, 0
    for q in batch:
        q = dict(q)
        q.pop("id", None)
        q["id"] = "x"
        while q["id"] == "x" or q["id"] in ids:
            q["id"] = secrets.token_hex(4)
        q.setdefault("d", today)
        k = (q.get("s"), json.dumps(q.get("q"), ensure_ascii=False), q.get("p", ""))
        er = check_q(q, d["units"])
        if k in keys: er.append("既存と重複")
        if er:
            rej += 1
            print("REJECT", q.get("s"), q.get("u"), str(q.get("q"))[:40], "／".join(er))
            continue
        ids.add(q["id"]); keys.add(k); d["questions"].append(q); add += 1
    d["version"] = today
    dump(d, p)
    print(f"追加 {add}問・REJECT {rej}問 → 合計 {len(d['questions'])}問")
    count(p)


def count(p):
    d = load(p)
    c = collections.Counter((q["s"], q["g"], q["u"], q["lv"]) for q in d["questions"])
    short, need = [], 0
    for s in SUBJ:
        for g, us in d["units"][s].items():
            for u in us:
                tg = TARGETS[d.get("weights", {}).get(s, {}).get(g, {}).get(u, "中")]
                for lv in (1, 2, 3):
                    n = c[(s, int(g), u, lv)]
                    if n < tg: short.append((n, s, g, u, lv)); need += tg - n
        for lv, tg in EXAM_TARGET.items():
            n = c[(s, 0, "受験対策", lv)]
            if n < tg: short.append((n, s, "0", "受験対策", lv)); need += tg - n
    kinds = collections.Counter(q["t"] for q in d["questions"])
    lvs = collections.Counter(q["lv"] for q in d["questions"])
    print("形式:", dict(kinds), "／難易度:", {LV[k]: v for k, v in sorted(lvs.items())}, f"／図つき: {sum(1 for q in d['questions'] if q.get('fig'))}")
    print(f"目標に足りない 単元×難易度: {len(short)} か所（あと {need}問）")
    es = [x for x in short if int(x[2]) >= 5]
    if es:  # 小学校（g=5・6）は1回の追加で約150問まで（README「1回の作業手順」）。中学と分けて見る
        print(f"  うち小学校（小5・小6）: {len(es)} か所 ／ 中学: {len(short) - len(es)} か所")
    for n, s, g, u, lv in sorted(short)[:300]:
        print(f"  {n:3d}問 {s} {'小' + g if int(g) >= 5 else g} {u} {LV[lv]}")


# ===== 単語帳（words.json） =====
# {"decks": {"<デッキ名>": {"s": 教科, "lang": "en"|"kobun"|"kanji"|"ja", "g": 学年(0=共通), "target": 目標数, "q1"/"q2": 出題文の型（任意）}}, "words": [...]}
# 漢字の書きは wx（まぎらわしい誤字3つ）を付けると、漢字を答える4択の誤答に使う
# 1語: id(8桁16進・固定), deck, w(見出し語), m(意味：中学生向けの代表的な意味を1〜2つ、「、」区切り),
#      pos(品詞：名・動・形・副・前・接・代・助・熟 など), ex(例文・任意), exj(例文の訳・任意), d(追加日), rv(見直し日・任意)
LV = {1: "基礎", 2: "標準", 3: "応用"}


def wcheck(x, decks):
    e = []
    for k in ("id", "deck", "w", "m", "pos"):
        if not x.get(k): e.append(f"{k} がない")
    if e: return e
    if x["deck"] not in decks: e.append(f"デッキが一覧にない: {x['deck']}")
    if not re.fullmatch(r"[0-9a-f]{8}", x["id"]): e.append("id の形式")
    if len(x["m"]) > 60: e.append("意味が長すぎる（60字まで）")
    if "wx" in x and not (isinstance(x["wx"], list) and len(x["wx"]) == 3 and x["w"] not in x["wx"]): e.append("wx は正解と違う3つ")
    return e


def wvalidate(p):
    d = load(p); errs = []
    ids = collections.Counter(x.get("id") for x in d["words"])
    errs += [f"id 重複 {i}" for i, n in ids.items() if n > 1]
    keys = collections.Counter((x["deck"], x["w"], x.get("pos")) for x in d["words"])
    errs += [f"見出し語の重複 {k}" for k, n in keys.items() if n > 1]
    for x in d["words"]:
        errs += [f"{x.get('id')} {m}" for m in wcheck(x, d["decks"])]
    for x in errs: print("NG", x)
    print("OK" if not errs else f"{len(errs)} 件のエラー", f"（{len(d['words'])}語）")
    return not errs


def wmerge(p, b):
    d = load(p); batch = load(b); batch = batch["words"] if isinstance(batch, dict) else batch
    ids = {x["id"] for x in d["words"]}; keys = {(x["deck"], x["w"], x.get("pos")) for x in d["words"]}
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
    add = rej = 0
    for x in batch:
        x = dict(x); x["id"] = "x"
        while x["id"] == "x" or x["id"] in ids: x["id"] = secrets.token_hex(4)
        x.setdefault("d", today)
        er = wcheck(x, d["decks"])
        if (x.get("deck"), x.get("w"), x.get("pos")) in keys: er.append("既存と重複")
        if er:
            rej += 1; print("REJECT", x.get("deck"), x.get("w"), "／".join(er)); continue
        ids.add(x["id"]); keys.add((x["deck"], x["w"], x.get("pos"))); d["words"].append(x); add += 1
    wdump(d, p); print(f"追加 {add}語・REJECT {rej}語 → 合計 {len(d['words'])}語"); wcount(p)


def wdump(d, p):
    head = {k: v for k, v in d.items() if k != "words"}
    s = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    s += ',\n "words": [\n' + ",\n".join(json.dumps(x, ensure_ascii=False) for x in d["words"]) + "\n ]\n}\n"
    open(p, "w", encoding="utf-8").write(s)


def wcount(p):
    d = load(p); c = collections.Counter(x["deck"] for x in d["words"])
    for k, v in d["decks"].items():
        print(f"  {c[k]:4d} / {v['target']}語 {k}{'（小学校）' if v.get('el') else ''}")


SF = {"数学": "math", "国語": "ja", "理科": "sci", "社会": "soc", "英語": "en"}
STATIC = ["index.html", "check.html", "manifest.webmanifest", "sw.js", "owl.webp", "owl-96.webp", "owl-face.png", "owl-face-96.png", ".nojekyll"]


def build(out):
    """公開用のサイトを out に作る。questions.json（正本）を教科ごとに分け、図解 ef は別ファイルにする。
    data/meta.json … 単元一覧・重さ・問題の索引 [id, 教科, 学年, 単元, 難易度, 追加日]
    data/q_<教科>.json … その教科の問題（ef なし）／ data/ef_<教科>.json … {id: ef}
    data/words.json … 暗記カード／ data/notes.json … 要点カード（questions.json の "notes"）"""
    import os, shutil
    os.makedirs(out + "/data", exist_ok=True)
    for f in STATIC:
        if os.path.exists(f): shutil.copy(f, out + "/" + f)
    if os.path.isdir("icons"): shutil.copytree("icons", out + "/icons", dirs_exist_ok=True)
    d = load("questions.json")
    meta = {k: v for k, v in d.items() if k not in ("questions", "notes")}
    meta["files"] = SF
    meta["idx"] = [[q["id"], q["s"], q["g"], q["u"], q["lv"], q.get("d", "")] for q in d["questions"]]
    w = load("words.json")
    meta["wver"] = w.get("version", "")
    J = lambda o, p: open(p, "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, separators=(",", ":")))
    J(meta, out + "/data/meta.json")
    aud = {}
    if os.path.exists("audio/index.json"):  # リスニングの音声（tools/make_audio.py で作る）
        os.makedirs(out + "/audio", exist_ok=True)
        for i, fn in load("audio/index.json").items():
            if os.path.exists("audio/" + fn): shutil.copy("audio/" + fn, out + "/audio/" + fn); aud[i] = fn
    for s, code in SF.items():
        qs = [dict({k: v for k, v in q.items() if k not in ("ef", "rv", "src")}, **({"aud": aud[q["id"]]} if q["id"] in aud else {})) for q in d["questions"] if q["s"] == s]
        J(qs, f"{out}/data/q_{code}.json")
        J({q["id"]: q["ef"] for q in d["questions"] if q["s"] == s and q.get("ef")}, f"{out}/data/ef_{code}.json")
    J(w, out + "/data/words.json")
    J(d.get("notes", []), out + "/data/notes.json")
    sizes = {f: os.path.getsize(out + "/data/" + f) for f in sorted(os.listdir(out + "/data"))}
    print("build OK", {k: f"{v // 1024}KB" for k, v in sizes.items()}, f"音声 {len(aud)}本")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "validate":
        sys.exit(0 if validate(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None) else 1)
    if cmd == "merge":
        merge(sys.argv[2], sys.argv[3])
    if cmd == "count":
        count(sys.argv[2])
    if cmd == "wvalidate":
        sys.exit(0 if wvalidate(sys.argv[2]) else 1)
    if cmd == "wmerge":
        wmerge(sys.argv[2], sys.argv[3])
    if cmd == "wcount":
        wcount(sys.argv[2])
    if cmd == "build":
        build(sys.argv[2] if len(sys.argv) > 2 else "_site")
