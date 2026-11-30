#!/usr/bin/env python3
# 図解（ef）の見本。解説の下に出る「板書風」の図。
# 書き方：viewBox="0 0 320 H"、線と文字は currentColor。強調は class="hl"（赤）、補助は class="sub"（茶）、
#   マーカーは class="mk"（黄色の帯。<rect>）、正解の印は class="ok"（緑）。色の値は直接書かない（夜の画面でも見えるように）。
import math, json, sys

def svg(body, h=180):
    return (f'<svg viewBox="0 0 320 {h}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linejoin="round" stroke-linecap="round" font-size="14">{body}</svg>')

def t(x, y, s, cls="", anchor="middle", size=None):
    c = f' class="{cls}"' if cls else ""
    fs = f' font-size="{size}"' if size else ""
    return f'<text x="{x:.0f}" y="{y:.0f}"{c}{fs} fill="currentColor" stroke="none" text-anchor="{anchor}">{s}</text>'

def ln(a, b, cls="", dash=False):
    c = f' class="{cls}"' if cls else ""
    d = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path{c}{d} d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}"/>'

def arrow(a, b, cls="hl"):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); h = 8
    p1 = (b[0] - h * math.cos(ang - .45), b[1] - h * math.sin(ang - .45))
    p2 = (b[0] - h * math.cos(ang + .45), b[1] - h * math.sin(ang + .45))
    return ln(a, b, cls) + f'<path class="{cls}" d="M{p1[0]:.1f} {p1[1]:.1f} L{b[0]:.1f} {b[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}"/>'

def mark(x, y, w, h):
    return f'<rect class="mk" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>'

EF = {}

# (−3)+(+8)：数直線で「−3から右へ8」
x0, sc = 40, 22   # −4 の位置と1目もり
X = lambda v: x0 + (v + 4) * sc
body = ln((20, 110), (305, 110)) + "".join(ln((X(v), 104), (X(v), 116)) + t(X(v), 134, str(v) if v >= 0 else "−" + str(-v), size=12) for v in range(-4, 9))
body += f'<circle cx="{X(-3)}" cy="110" r="5" fill="currentColor"/>' + f'<circle class="hl" cx="{X(5)}" cy="110" r="6"/>'
body += f'<path class="hl" d="M{X(-3)} 98 Q{(X(-3)+X(5))/2} 40 {X(5)} 98"/>' + arrow((X(5) - 10, 88), (X(5), 98))
body += t((X(-3) + X(5)) / 2, 50, "＋8 → 右へ8進む", "hl") + t(X(-3), 160, "スタート", "sub", size=12) + t(X(5), 160, "答え 5", "hl", size=13)
EF["(−3)+(+8) を計算しなさい。"] = svg(body, 175)

# 円周角は中心角の半分
O, r = (110, 95), 70
pt = lambda d: (O[0] + r * math.cos(math.radians(d)), O[1] + r * math.sin(math.radians(d)))
A, B, P = pt(130), pt(30), pt(270)
body = f'<circle cx="{O[0]}" cy="{O[1]}" r="{r}"/>' + ln(O, A, "hl") + ln(O, B, "hl") + ln(P, A) + ln(P, B)
body += f'<circle cx="{O[0]}" cy="{O[1]}" r="3" fill="currentColor"/>' + t(O[0] + 2, O[1] + 28, "100°", "hl") + t(P[0], P[1] + 34, "50°", "ok")
body += t(P[0], P[1] - 8, "P") + t(A[0] - 10, A[1] + 12, "A") + t(B[0] + 10, B[1] + 8, "B") + t(O[0] - 12, O[1] - 4, "O")
body += mark(200, 52, 112, 26) + t(256, 70, "円周角＝中心角÷2", size=13) + t(256, 104, "100°÷2＝50°", "hl") + t(256, 134, "同じ弧ABに", "sub", size=12) + t(256, 150, "対する角どうし", "sub", size=12)
EF["図の円Oで、∠AOB=100° のとき、円周角 x（∠APB）は何度？"] = svg(body, 180)

# 三角形の内角の和：3つの角を集めると一直線
body = ln((30, 150), (150, 150)) + ln((30, 150), (110, 40)) + ln((110, 40), (150, 150))
body += t(52, 142, "50°", size=12) + t(134, 142, "60°", size=12) + t(110, 64, "x", "hl")
body += arrow((165, 95), (195, 95), "sub") + ln((205, 130), (310, 130))
body += f'<path class="sub" d="M257 130 L215 98"/><path class="sub" d="M257 130 L292 92"/>'
body += t(230, 122, "50°", size=12) + t(258, 104, "x", "hl") + t(288, 122, "60°", size=12) + t(257, 158, "合わせて180°（一直線）", "hl", size=13)
body += t(160, 30, "180−(50+60)＝70", "ok", size=15)
EF["図の三角形で、x の大きさは何度？"] = svg(body, 170)

if __name__ == "__main__":
    sys.path.insert(0, ".")
    import qtool
    d = qtool.load("questions.json"); n = 0
    for q in d["questions"]:
        if q["q"] in EF and not q.get("ef"): q["ef"] = EF[q["q"]]; n += 1
    qtool.dump(d, "questions.json"); print("図解を付けた問題:", n)
