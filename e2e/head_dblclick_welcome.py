from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.goto('http://localhost:8765/index.html'); pg.wait_for_selector('#out')
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector('#out')
    print('welcome errors:',repr(pg.evaluate("st.textContent")))
    t="\n\n  +-----+     +-----+\n  | a   |  \n  +-----+     +-----+"
    t="\n\n  +-----+     +-----+\n  | a   |---->| b   |\n  +-----+     +-----+"
    pg.evaluate("t=>localStorage.setItem('asciibox.diagram',t)",t); pg.reload(); pg.wait_for_selector('#out')
    CW=pg.evaluate("caret.getBoundingClientRect().width")
    l,tp=pg.evaluate("(()=>{const r=ed.getBoundingClientRect();return [r.left,r.top]})()")
    xy=lambda r,c:(l+(c+.5)*CW,tp+r*20+10)
    print(pg.evaluate("out.textContent"))
    pg.mouse.dblclick(*xy(3,13)); pg.wait_for_timeout(300)   # on the head
    print(repr(pg.evaluate("out.textContent")))
    b.close()
