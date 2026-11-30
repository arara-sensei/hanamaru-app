#!/usr/bin/env python3
"""はなまる先生 学習アプリ：問題データの道具

  python3 qtool.py validate questions.json [前の版.json]   … 形式チェック（前の版を渡すと id の消失・変更もチェック）
  python3 qtool.py merge questions.json batch.json         … 新しい問題を結合（id・追加日は自動）
  python3 qtool.py count questions.json                    … 単元ごとの問題数と不足

1問の形式（t で種類を分ける）
  共通: id(8桁16進・固定), s(教科), g(学年1〜3／社会は分野1地理・2歴史・3公民／0は受験対策),
        u(単元), t, q(問題文), e(解説), d(追加日), src(根拠・任意), p(読解の本文・任意), rv(見直し日・任意)
  t="mc"    4択      a(正解), w([誤答3])
  t="num"   数値入力 a(正解の表記), alt([ほかに正解とする表記]・任意), unit(答えの単位・任意)
  t="order" 並べ替え a([正しい順の語句])、sep(つなぎ文字 英語は" " 日本語は"")、w は使わない
  fig（任意）: 図の SVG 文字列。<svg viewBox="0 0 300 H" … fill="none" stroke="currentColor"> で始め、
        文字は <text fill="currentColor" stroke="none">。script・on〜属性・href・外部画像は禁止
"""
import json, sys, secrets, datetime, re, collections

KINDS = {"mc", "num", "order"}
SUBJ = ["数学", "国語", "理科", "社会", "英語"]
TARGET = 20  # 1単元あたりの目標問題数（受験対策は教科ごとに40）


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
    for k in ("id", "s", "g", "u", "t", "q", "e", "a"):
        if k not in q or q[k] in ("", None):
            e.append(f"{k} がない")
    if e:
        return e
    if not re.fullmatch(r"[0-9a-f]{8}", q["id"]): e.append("id の形式")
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
    if t == "num":
        if not isinstance(q["a"], str): e.append("num の a は文字列")
        if "w" in q: e.append("num に w は不要")
    if t == "order":
        if not (isinstance(q["a"], list) and len(q["a"]) >= 3): e.append("order の a は3語以上の配列")
        if len(set(q["a"])) != len(q["a"]): e.append("order の語句が重複（並びが一つに決まらない）")
        if "sep" not in q: e.append("order に sep がない")
    f = q.get("fig")
    if f is not None:
        if not (isinstance(f, str) and f.startswith("<svg") and f.rstrip().endswith("</svg>")): e.append("fig は <svg>…</svg>")
        elif re.search(r"<script|\son\w+\s*=|href|<image|<foreignObject|javascript:", f, re.I): e.append("fig に使えない要素・属性")
        elif len(f) > 8000: e.append("fig が大きすぎる（8000字まで）")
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
    c = collections.Counter((q["s"], q["g"], q["u"]) for q in d["questions"])
    short = []
    for s in SUBJ:
        for g, us in d["units"][s].items():
            for u in us:
                n = c[(s, int(g), u)]
                if n < TARGET: short.append((n, s, g, u))
        n = c[(s, 0, "受験対策")]
        if n < 40: short.append((n, s, "0", "受験対策"))
    kinds = collections.Counter(q["t"] for q in d["questions"])
    print("形式:", dict(kinds), "／ 目標に足りない単元:", len(short))
    for n, s, g, u in sorted(short)[:200]:
        print(f"  {n:3d}問 {s} {g} {u}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "validate":
        sys.exit(0 if validate(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None) else 1)
    if cmd == "merge":
        merge(sys.argv[2], sys.argv[3])
    if cmd == "count":
        count(sys.argv[2])
