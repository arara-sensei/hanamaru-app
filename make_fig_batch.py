#!/usr/bin/env python3
# 図つき問題の見本（図形の単元）。図は SVG（viewBox 0 0 300 200、線は currentColor）
import json, math

def svg(body, h=200):
    return (f'<svg viewBox="0 0 300 {h}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linejoin="round" stroke-linecap="round" font-size="15">{body}</svg>')

def t(x, y, s, anchor="middle"):
    return f'<text x="{x:.0f}" y="{y:.0f}" fill="currentColor" stroke="none" text-anchor="{anchor}">{s}</text>'

def poly(*pts):
    return '<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ' Z"/>'

def line(a, b):
    return f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}"/>'

def pt(c, r, deg):
    return (c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg)))

Q = []
def tri_by_angles(bx, by, base, angB, angC):
    # 底辺BC（左B→右C）と両端の角から、頂点Aを求める
    tb, tc = math.tan(math.radians(angB)), math.tan(math.radians(angC))
    x = base * tc / (tb + tc); h = x * tb
    return (bx + x, by - h), (bx, by), (bx + base, by)
def add(s, g, u, t_, q, a, e, fig, w=None, unit=None):
    d = {"s": s, "g": g, "u": u, "t": t_, "q": q, "a": a, "e": e, "fig": fig}
    if w: d["w"] = w
    if unit: d["unit"] = unit
    Q.append(d)

# 1・2 おうぎ形（半径6cm・中心角60°）
O = (150, 175); r = 120
P1, P2 = pt(O, r, 240), pt(O, r, 300)
sector = svg(f'<path d="M{O[0]} {O[1]} L{P1[0]:.1f} {P1[1]:.1f} A{r} {r} 0 0 1 {P2[0]:.1f} {P2[1]:.1f} Z"/>'
             + t(O[0], O[1] + 18, "O") + t(O[0], O[1] - 30, "60°") + t((O[0] + P1[0]) / 2 - 22, (O[1] + P1[1]) / 2, "6cm"))
add("数学", 1, "平面図形", "mc", "図のおうぎ形の弧の長さは？（半径6cm、中心角60°）", "2πcm", "2π×6×60/360=2π。弧の長さは「円周×中心角/360」で求めます。", sector, ["6πcm", "πcm", "4πcm"])
add("数学", 1, "平面図形", "mc", "図のおうぎ形の面積は？（半径6cm、中心角60°）", "6πcm²", "π×6²×60/360=6π。面積は「円の面積×中心角/360」です。", sector, ["12πcm²", "3πcm²", "36πcm²"])

# 3 円柱
cyl = svg('<ellipse cx="150" cy="40" rx="70" ry="18"/><path d="M80 40 L80 160 M220 40 L220 160"/>'
          '<path d="M80 160 A70 18 0 0 0 220 160"/><path d="M80 160 A70 18 0 0 1 220 160" stroke-dasharray="5 5"/>'
          '<path d="M150 40 L220 40" stroke-dasharray="4 4"/>' + t(185, 56, "3cm") + t(238, 105, "5cm", "start"))
add("数学", 1, "空間図形", "mc", "図の円柱の体積は？（底面の半径3cm、高さ5cm）", "45πcm³", "底面積π×3²=9π に高さ5をかけて 45π。柱体の体積は「底面積×高さ」。", cyl, ["15πcm³", "30πcm³", "90πcm³"])

# 4 円錐
cone = svg('<path d="M150 20 L80 160 M150 20 L220 160"/><path d="M80 160 A70 18 0 0 0 220 160"/><path d="M80 160 A70 18 0 0 1 220 160" stroke-dasharray="5 5"/>'
           '<path d="M150 20 L150 160 L220 160" stroke-dasharray="4 4"/>' + t(185, 152, "3cm") + t(157, 110, "4cm", "start"))
add("数学", 1, "空間図形", "mc", "図の円錐の体積は？（底面の半径3cm、高さ4cm）", "12πcm³", "1/3×π×3²×4=12π。錐体は柱体の3分の1です。", cone, ["36πcm³", "4πcm³", "15πcm³"])

# 5 三角形の内角
A, B, C = tri_by_angles(45, 175, 210, 50, 60)
tri = svg(poly(A, B, C) + t(A[0], A[1] + 32, "x") + t(B[0] + 28, B[1] - 8, "50°") + t(C[0] - 28, C[1] - 8, "60°"), 190)
add("数学", 2, "平行と合同", "num", "図の三角形で、x の大きさは何度？", "70", "三角形の内角の和は180°。180−(50+60)=70。", tri, unit="°")

# 6 二等辺三角形
A, B, C = tri_by_angles(95, 175, 110, 70, 70)
mAB, mAC = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
ticks = line((mAB[0] - 6, mAB[1] - 3), (mAB[0] + 6, mAB[1] + 3)) + line((mAC[0] - 6, mAC[1] + 3), (mAC[0] + 6, mAC[1] - 3))
iso = svg(poly(A, B, C) + ticks + t(A[0], A[1] + 30, "40°") + t(B[0] + 22, B[1] - 8, "x") + t(A[0], A[1] - 6, "A") + t(B[0] - 10, B[1] + 6, "B") + t(C[0] + 10, C[1] + 6, "C"), 195)
add("数学", 2, "三角形と四角形", "num", "図の三角形ABCは AB=AC の二等辺三角形で、∠A=40°です。x（∠B）は何度？", "70", "二等辺三角形の底角は等しいので (180−40)÷2=70。", iso, unit="°")

# 7 外角
A, B, C = tri_by_angles(30, 170, 210, 45, 70); D = (285, 170)
ext = svg(poly(A, B, C) + line(C, D) + t(A[0] + 2, A[1] + 30, "65°") + t(B[0] + 26, B[1] - 8, "45°") + t(C[0] + 24, C[1] - 10, "x"), 190)
add("数学", 2, "平行と合同", "num", "図で、x の大きさは何度？", "110", "三角形の外角は、となり合わない2つの内角の和に等しい。65+45=110。", ext, unit="°")

# 8 相似（DE∥BC）
A, B, C = (150, 20), (40, 180), (260, 180)
D = (A[0] + (B[0] - A[0]) * 4 / 6, A[1] + (B[1] - A[1]) * 4 / 6)
E = (A[0] + (C[0] - A[0]) * 4 / 6, A[1] + (C[1] - A[1]) * 4 / 6)
sim = svg(poly(A, B, C) + line(D, E) + t(A[0], A[1] - 4, "A") + t(B[0] - 10, B[1] + 8, "B") + t(C[0] + 10, C[1] + 8, "C")
          + t(D[0] - 10, D[1], "D") + t(E[0] + 10, E[1], "E") + t((A[0] + D[0]) / 2 - 18, (A[1] + D[1]) / 2, "4cm")
          + t((D[0] + B[0]) / 2 - 18, (D[1] + B[1]) / 2, "2cm") + t((D[0] + E[0]) / 2, D[1] - 6, "6cm"), 200)
add("数学", 3, "相似", "num", "図で DE∥BC、AD=4cm、DB=2cm、DE=6cm のとき、BC の長さは何cm？", "9", "△ADE∽△ABC で相似比は AD：AB=4：6=2：3。BC=6×3/2=9。", sim, unit="cm")

# 9 円周角
Oc, r = (150, 100), 70
Ap, Bp, Pp = pt(Oc, r, 130), pt(Oc, r, 30), pt(Oc, r, 270)
circ = svg(f'<circle cx="{Oc[0]}" cy="{Oc[1]}" r="{r}"/>' + line(Oc, Ap) + line(Oc, Bp) + line(Pp, Ap) + line(Pp, Bp)
           + f'<circle cx="{Oc[0]}" cy="{Oc[1]}" r="2.5" fill="currentColor"/>' + t(Oc[0] + 4, Oc[1] + 30, "100°") + t(Oc[0] - 14, Oc[1] - 4, "O")
           + t(Pp[0], Pp[1] - 8, "P") + t(Pp[0], Pp[1] + 32, "x") + t(Ap[0] - 12, Ap[1] + 10, "A") + t(Bp[0] + 12, Bp[1] + 6, "B"), 190)
add("数学", 3, "円", "num", "図の円Oで、∠AOB=100° のとき、円周角 x（∠APB）は何度？", "50", "円周角は、同じ弧に対する中心角の半分。100÷2=50。", circ, unit="°")

# 10 長方形の対角線
rect = svg('<rect x="50" y="40" width="200" height="120"/>' + line((50, 160), (250, 40)) + t(150, 182, "8cm") + t(266, 104, "6cm", "start"), 195)
add("数学", 3, "三平方の定理", "num", "図の長方形（縦6cm、横8cm）の対角線の長さは何cm？", "10", "√(6²+8²)=√100=10。", rect, unit="cm")

json.dump(Q, open("batch_fig.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
# 検算
assert abs(2 * math.pi * 6 * 60 / 360 - 2 * math.pi) < 1e-9 and abs(math.pi * 36 / 6 - 6 * math.pi) < 1e-9
assert 9 * 5 == 45 and 9 * 4 / 3 == 12 and 180 - 110 == 70 and (180 - 40) / 2 == 70 and 65 + 45 == 110
assert 6 * 6 / 4 == 9 and 100 / 2 == 50 and math.hypot(6, 8) == 10
print(len(Q), "問")
