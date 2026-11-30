#!/usr/bin/env python3
"""アプリの主な操作を自動で確かめる（GitHub Actions でも公開前に実行）
  python3 qtool.py build _site && python3 tests/smoke.py _site
ホーム（初回の学年質問）→ 教科 → 単元の演習（4択・数値入力・並べ替え・リスニングに答える）→ 結果 →
要点 → 暗記カード → 4択テスト → 受験対策 → 復習 → 記録 → 先生用チェック画面。
ページのエラーが1つでも出たら失敗にする。"""
import asyncio, json, sys, threading, http.server, functools, socketserver
from playwright.async_api import async_playwright

ROOT = sys.argv[1] if len(sys.argv) > 1 else "_site"
PORT = 8799


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), h) as s:
        s.serve_forever()


async def answer_all(pg, errs):
    for _ in range(25):
        if await pg.query_selector(".big"):
            return True
        if await pg.query_selector("#numv"):
            await pg.fill("#numv", "1"); await pg.click("#numf button")
        elif await pg.query_selector(".toks .tok:not([disabled])"):
            while await pg.query_selector(".toks .tok:not([disabled])"):
                await pg.click(".toks .tok:not([disabled]) >> nth=0")
            await pg.click("#ordOk")
        elif await pg.query_selector(".ch:not([disabled])"):
            if await pg.query_selector("#play"):
                await pg.click("#play")
            await pg.click(".ch >> nth=0")
        await pg.wait_for_selector("#next", timeout=8000)
        await pg.wait_for_timeout(150)
        await pg.click("#next")
    errs.append("結果画面まで行けなかった")
    return False


async def main():
    threading.Thread(target=serve, daemon=True).start()
    errs, steps = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        base = f"http://127.0.0.1:{PORT}/"
        await pg.goto(base + "index.html"); await pg.wait_for_selector("[data-og]")
        await pg.click("[data-og='2']"); steps.append("初回の学年質問")
        await pg.click("[data-sub=数学]"); await pg.click("[data-u] >> nth=0"); await pg.wait_for_selector(".qtext")
        await answer_all(pg, errs); steps.append("数学の演習")
        await pg.wait_for_selector(".toast", timeout=5000); steps.append("クエスト達成の通知")
        await pg.click("nav [data-go=home]"); await pg.wait_for_selector(".tree-card .quest.done"); steps.append("はなまるの木とクエスト")
        await pg.click("nav [data-go=home]"); await pg.click("[data-sub=英語]"); await pg.click("[data-g='3']")
        await pg.click("[data-u] >> nth=0"); await pg.wait_for_selector(".qtext")
        await answer_all(pg, errs); steps.append("英語の演習")
        await pg.click("nav [data-go=home]"); await pg.click("[data-sub=英語]"); await pg.click("[data-g='1']")
        await pg.click("[data-u]:has-text('リスニング') >> nth=0"); await pg.wait_for_selector("#play")
        await answer_all(pg, errs); steps.append("リスニング")
        await pg.click("nav [data-go=home]"); await pg.click("[data-sub=理科]"); await pg.wait_for_timeout(800)
        await pg.wait_for_selector("[data-note]", timeout=15000)
        await pg.click("[data-note] >> nth=0"); await pg.wait_for_selector("#ngo"); await pg.wait_for_selector(".efig svg")
        await pg.click("#ngo"); await pg.wait_for_selector(".qtext"); await answer_all(pg, errs); steps.append("要点カード→単元の演習")
        await pg.click("nav [data-go=vocab]"); await pg.wait_for_selector("[data-deck]", timeout=15000)
        await pg.click("[data-deck] >> nth=0"); await pg.click("#cB"); await pg.click("#fl"); await pg.click("#ng")
        await pg.click("#quit"); await pg.click("#t1"); await pg.wait_for_selector(".qtext")
        await answer_all(pg, errs); steps.append("暗記カード")
        await pg.click("nav [data-go=exam]"); await pg.click("#mix"); await pg.wait_for_selector(".qtext")
        await answer_all(pg, errs); steps.append("受験対策")
        await pg.evaluate("""()=>{const k='hanamaru-app-v1';const r=JSON.parse(localStorage.getItem(k));for(const i in r.ans){if(r.ans[i].lv<3)r.ans[i].due=0}localStorage.setItem(k,JSON.stringify(r))}""")
        await pg.reload(); await pg.wait_for_selector(".today", timeout=15000)
        await pg.click("nav [data-go=review]"); await pg.wait_for_timeout(800)
        if await pg.query_selector("#rv"):
            await pg.click("#rv"); await pg.wait_for_selector(".qtext"); await answer_all(pg, errs); steps.append("はなまる復習")
        await pg.click("nav [data-go=record]"); await pg.wait_for_selector(".badges"); steps.append("記録")
        await pg.goto(base + "check.html"); await pg.wait_for_function("document.querySelector('#info').textContent.length>0", timeout=20000)
        await pg.click("#go"); await pg.wait_for_selector(".q"); steps.append("先生用チェック")
        await b.close()
    print("確認した操作:", "・".join(steps))
    if errs:
        print("NG"); [print(" -", e) for e in errs]; sys.exit(1)
    print("OK")


asyncio.run(main())
