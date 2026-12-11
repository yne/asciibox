import json, sys
from playwright.sync_api import sync_playwright
import os
URL = os.environ.get('ASCIIBOX_URL', 'http://localhost:8765/index.html')
fails = 0
def check(ok, msg, extra=''):
    global fails
    print('ok  ' if ok else 'FAIL', msg, '' if ok else f'   got: {extra!r}'); fails += 0 if ok else 1
AB = '\n'.join(['+---+', '| A |', '+---+', '', '', '        +---+', '        | B |', '        +---+', '', ''])
TXT = '\n'.join(['+' + '-'*48 + '+', '|' + ' see https://ex.org/a|b and https://x.io'.ljust(48) + '|', '|' + ' '*48 + '|', '|' + ' '*48 + '|', '+' + '-'*48 + '+', '', '', '', '', '', ''])
with sync_playwright() as p:
    br = p.chromium.launch()
    def page(init, mobile=False):
        ctx = br.new_context(viewport={'width': 800, 'height': 560}, **({'has_touch': True, 'is_mobile': True, 'device_scale_factor': 2} if mobile else {}))
        pg = ctx.new_page(); pg.errs = []; pg.ctx = ctx
        pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        pg.add_init_script("window.__opened=[];window.open=(u,t,f)=>{__opened.push([u,t,f]);return null};if(!localStorage.getItem('seen')){localStorage.setItem('seen','1');localStorage.setItem('asciibox.diagram',%s)}localStorage.setItem('asciibox.glyphs','0')" % json.dumps(init))
        pg.goto(URL); pg.wait_for_timeout(350)
        geo = pg.evaluate("""(()=>{const s=document.createElement('span');s.textContent='M'.repeat(10);ed.append(s);const w=s.getBoundingClientRect().width/10;s.remove();const r=ed.getBoundingClientRect();return {cw:w,x:r.left,y:r.top}})()""")
        pg.xy = lambda r, c, dx=0, dy=0: (geo['x'] + (c + .5) * geo['cw'] + dx, geo['y'] + r * 20 + 10 + dy)
        pg.out = lambda: pg.evaluate("document.getElementById('out').textContent").rstrip('\n')
        pg.rows = lambda: pg.out().split('\n')
        pg.status = lambda: pg.evaluate("document.getElementById('st').textContent")
        def drag(a, z, steps=10):
            pg.mouse.move(*a if isinstance(a, tuple) and isinstance(a[0], float) else pg.xy(*a)); pg.mouse.down()
            pg.mouse.move(*z if isinstance(z[0], float) else pg.xy(*z), steps=steps); pg.mouse.up(); pg.wait_for_timeout(150)
        pg.drag = drag; return pg

    # ---- links, flip, undo, move, delete, persistence, flush ----
    pg = page(AB)
    pg.drag((2, 2), (6, 8)); t = pg.out(); check('>' in t and 'o' in t, 'drag border -> border creates a link', t)
    head = [(r, l.index('>')) for r, l in enumerate(t.split('\n')) if '>' in l][0]
    pg.mouse.click(*pg.xy(*head)); check('^' in pg.out() and '>' not in pg.out(), 'click on the arrow head inverts the link', pg.out())
    pg.keyboard.press('Control+z'); check('>' in pg.out() and '^' not in pg.out(), 'Ctrl+Z undoes the inversion', pg.out())
    pg.drag((5, 10), (5, 20)); check('+---+' in pg.rows()[5][18:], 'dragging the top border moves a box', pg.rows()[5])
    pg.mouse.click(*pg.xy(0, 2)); pg.keyboard.press('Delete'); pg.wait_for_timeout(150)
    check(not pg.rows()[0].startswith('+---+'), 'Delete on a border removes the box', pg.rows()[0])
    expect = pg.out(); pg.reload(); pg.wait_for_timeout(300)
    check(pg.out() == expect, 'diagram survives a reload (localStorage)', (expect, pg.out()))
    pg.click('#flush'); check(pg.out().strip() == '', 'flush empties the canvas', pg.out())
    pg.click('#undo'); check('+' in pg.out(), 'undo after flush restores it', pg.out())
    check(pg.errs == [], 'no page errors', pg.errs)

    # ---- minimal 3x3 box in every direction ----
    pg = page('\n'.join([''] * 14))
    def box_at(r, c):
        R = pg.rows()
        try: return R[r][c:c+3] == '+-+' and R[r+1][c] == '|' and R[r+1][c+2] == '|' and R[r+2][c:c+3] == '+-+'
        except IndexError: return False
    pg.drag((2, 30), (3, 31)); check(box_at(2, 30), 'tiny drag down-right -> 3x3 box', pg.rows()[2:5])
    pg.drag((8, 40), (7, 39)); check(box_at(6, 38), 'tiny drag up-left -> 3x3 box going up-left', pg.rows()[5:10])
    pg.drag((2, 50), (1, 51)); check(box_at(0, 50), 'tiny drag up-right -> box going up-right', pg.rows()[0:4])
    pg.drag((8, 56), (9, 55)); check(box_at(8, 54), 'tiny drag down-left -> box going down-left', pg.rows()[7:11])
    pg.drag(pg.xy(11, 5), pg.xy(11, 5, 6, 6), steps=3); check(box_at(11, 5), 'a few pixels in one cell -> 3x3 box', pg.rows()[10:14])

    # ---- desktop typing + URLs ----
    pg = page(TXT)
    pg.mouse.click(*pg.xy(2, 3)); pg.keyboard.type('hi'); check(pg.rows()[2][3:5] == 'hi', 'desktop typing lands once per key', pg.rows()[2])
    pg.keyboard.press('Backspace'); check(pg.rows()[2][3:5] == 'h ', 'Backspace erases the previous character', pg.rows()[2])
    pg.mouse.click(*pg.xy(8, 3)); pg.keyboard.type('q'); check('text must be inside a box' in pg.status(), 'typing outside a box shows the hint', pg.status())
    line = TXT.split('\n')[1]
    pg.mouse.dblclick(*pg.xy(1, line.index('https://ex') + 6)); o = pg.evaluate("__opened")
    check(len(o) == 1 and o[0][0] == 'https://ex.org/a', 'double-click opens the URL, which stops at |', o)
    pg.evaluate("__opened.length=0"); pg.keyboard.down('Control'); pg.mouse.click(*pg.xy(1, line.index('https://x.io') + 3)); pg.keyboard.up('Control')
    o = pg.evaluate("__opened"); check(len(o) == 1 and o[0][0] == 'https://x.io', 'Ctrl+click opens the URL (up to the end of the text)', o)
    pg.evaluate("__opened.length=0"); pg.mouse.dblclick(*pg.xy(1, 2)); check(pg.evaluate("__opened") == [], 'double-click on plain text opens nothing')
    check(pg.errs == [], 'no page errors (desktop)', pg.errs)

    # ---- touch / virtual keyboard ----
    pg = page(TXT, mobile=True)
    pg.touchscreen.tap(*pg.xy(2, 3)); pg.wait_for_timeout(100)
    check(pg.evaluate("document.activeElement.id") == 'caret', 'tap focuses the caret <input> (raises the virtual keyboard)')
    pg.keyboard.insert_text('ab'); check(pg.rows()[2][3:5] == 'ab', 'virtual keyboard insertText is typed', pg.rows()[2])
    pg.evaluate("caret.dispatchEvent(new InputEvent('beforeinput',{inputType:'deleteContentBackward',cancelable:true,bubbles:true}))")
    check(pg.rows()[2][3:5] == 'a ', 'virtual keyboard Backspace erases text', pg.rows()[2])
    pg.touchscreen.tap(*pg.xy(3, 3)); pg.wait_for_timeout(100)
    cdp = pg.ctx.new_cdp_session(pg)
    for s in ('h', 'he', 'hel'): cdp.send('Input.imeSetComposition', {'text': s, 'selectionStart': len(s), 'selectionEnd': len(s)})
    check(pg.rows()[3][3:6] == 'hel', 'IME composition is shown live', pg.rows()[3])
    cdp.send('Input.insertText', {'text': 'hello'}); check(pg.rows()[3][3:8] == 'hello', 'committed (autocorrected) word replaces it', pg.rows()[3])
    check(pg.errs == [], 'no page errors (touch)', pg.errs)
    br.close()
raise SystemExit(fails)
