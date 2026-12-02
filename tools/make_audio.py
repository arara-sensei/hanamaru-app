#!/usr/bin/env python3
"""リスニング問題（t=listen）の音声を、自然な英語の読み上げ（Kokoro）で mp3 にする。

  python3 tools/make_audio.py [questions.json] [audio/]

- 1問1ファイル：audio/<id>-<ハッシュ8桁>.mp3（英文や声の決め方が変わるとハッシュが変わり、作り直す）
- audio/index.json に {id: ファイル名} を書く。使われなくなったファイルは消す
- すでにあるファイルは作り直さない（毎回の公開で、新しい問題の分だけ作る）
- 会話は「A: 」「Ken: 」などの話し手ごとに声を変える（A は女性、B は男性。名前は下の表で男女を決める）
- モデル：KOKORO_DIR（既定 ~/.kokoro）に kokoro-v1.0.int8.onnx と voices-v1.0.bin。なければ GitHub からダウンロード
"""
import hashlib, json, os, re, sys, urllib.request

Q = sys.argv[1] if len(sys.argv) > 1 else "questions.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "audio"
MD = os.path.expanduser(os.environ.get("KOKORO_DIR", "~/.kokoro"))
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.int8.onnx", "voices-v1.0.bin"]
VER = "k1"  # 声の決め方を変えたら上げる（全部作り直しになる）

F1, F2, M1, M2 = "af_heart", "af_bella", "am_michael", "am_fenrir"
MALE = {"ken", "tom", "bob", "mike", "john", "taro", "takuya", "kenta", "yuto", "shota", "hiroshi", "jack", "paul", "david",
        "daniel", "mark", "sam", "ben", "kevin", "father", "dad", "brother", "grandpa", "grandfather", "boy", "man", "mr", "mr.",
        "b", "takeshi", "ryo", "kaito", "haruto", "riku", "sota", "daiki", "chris", "brown", "peter", "james", "tim", "nick"}
FEMALE = {"emi", "yuki", "mother", "mom", "mrs", "mrs.", "ms", "ms.", "lisa", "mary", "jane", "kate", "emma", "aya", "mika", "saki",
          "yui", "lucy", "amy", "sarah", "meg", "nancy", "sister", "grandma", "grandmother", "girl", "woman", "a", "miki", "hana",
          "nana", "rina", "mai", "aoi", "kumi", "beth", "ann", "anna", "judy", "linda", "green", "smith"}


def gender(name):
    n = name.lower().strip()
    w = n.split()
    if n in MALE or (w and w[0] in MALE): return "m"
    if n in FEMALE or (w and w[0] in FEMALE): return "f"
    return None


def plan(q):
    """[(声, 文)] を返す"""
    lines = [l.strip() for l in q["audio"].split("\n") if l.strip()]
    seq, who = [], {}
    for l in lines:
        m = re.match(r"^([A-Z][A-Za-z.]*(?: [A-Z][a-z]+)?):\s*(.+)$", l)
        seq.append((m.group(1), m.group(2)) if m else (None, l))
    speakers = [s for s, _ in seq if s]
    if speakers:
        used = {"m": [M1, M2], "f": [F1, F2]}
        order = []
        for s in speakers:
            if s not in order: order.append(s)
        for i, s in enumerate(order):
            g = gender(s) or ("f" if i % 2 == 0 else "m")
            if not used[g]: g = "m" if g == "f" else "f"
            who[s] = used[g].pop(0) if used[g] else F1
        return [(who.get(s, F1), t) for s, t in seq]
    # ひとりで話す：自己紹介の名前で男女を決める。わからなければ id で交互に
    m = re.search(r"(?:I'm|I am|My name is)\s+([A-Z][a-z]+)", q["audio"])
    g = gender(m.group(1)) if m else None
    if g is None: g = "f" if int(q["id"], 16) % 2 == 0 else "m"
    v = F1 if g == "f" else M1
    return [(v, t) for _, t in seq]


def main():
    d = json.load(open(Q, encoding="utf-8"))
    L = [q for q in d["questions"] if q.get("t") == "listen" and q.get("audio")]
    os.makedirs(OUT, exist_ok=True)
    want = {}
    for q in L:
        p = plan(q)
        speed = 0.92 if q.get("g") == 1 else 0.97
        h = hashlib.sha1(json.dumps([VER, p, speed], ensure_ascii=False).encode()).hexdigest()[:8]
        want[q["id"]] = (f"{q['id']}-{h}.mp3", p, speed)
    todo = [(i, w) for i, w in want.items() if not os.path.exists(os.path.join(OUT, w[0]))]
    print(f"リスニング {len(L)}問・新しく作る音声 {len(todo)}本")
    if todo:
        import numpy as np, soundfile as sf
        from kokoro_onnx import Kokoro
        os.makedirs(MD, exist_ok=True)
        for f in FILES:
            if not os.path.exists(os.path.join(MD, f)):
                print("ダウンロード", f); urllib.request.urlretrieve(URL + f, os.path.join(MD, f))
        k = Kokoro(os.path.join(MD, FILES[0]), os.path.join(MD, FILES[1]))
        for n, (i, (fn, p, speed)) in enumerate(todo, 1):
            chunks, sr = [], 24000
            for v, t in p:
                a, sr = k.create(t, voice=v, speed=speed, lang="en-us")
                if chunks: chunks.append(np.zeros(int(sr * 0.55), dtype=a.dtype))
                chunks.append(a)
            pad = np.zeros(int(sr * 0.25), dtype=chunks[0].dtype)
            sf.write(os.path.join(OUT, fn), np.concatenate([pad] + chunks + [pad]), sr, format="MP3", subtype="MPEG_LAYER_III")
            if n % 10 == 0: print(f"  {n}/{len(todo)}")
    keep = {w[0] for w in want.values()} | {"index.json"}
    for f in os.listdir(OUT):
        if f not in keep: os.remove(os.path.join(OUT, f))
    json.dump({i: w[0] for i, w in sorted(want.items())}, open(os.path.join(OUT, "index.json"), "w"), ensure_ascii=False, indent=0)
    print("audio OK")


if __name__ == "__main__":
    main()
