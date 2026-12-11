import json, gzip, base64, sys
from playwright.sync_api import sync_playwright
import os
URL = os.environ.get('ASCIIBOX_URL', 'http://localhost:8765/index.html')
rows = ['+--------------+', '|              |', '|              |', '|              |', '+--------------+', '', '',
        '+----------------------------+', '|  +---+      +---+          |', '|  | A |----->| B |          |', '|  +---+      +---+          |', '+----------------------------+', '', '']
DIAGRAM = '\n'.join(rows); CONTAINER = '\n'.join(rows[7:12])
fails = 0
def check(ok, msg, extra=''):
    global fails
    print('ok  ' if ok else 'FAIL', msg, '' if ok else f'   got: {extra!r}'); fails += 0 if ok else 1
b64 = lambda s: base64.urlsafe_b64encode(gzip.compress(s.encode())).decode().rstrip('=')
with sync_playwright() as p:
    br = p.chromium.launch()
    def page(init=DIAGRAM, hash='', ctx=None):
        ctx = ctx or br.new_context(viewport={'width': 900, 'height': 600}, permissions=['clipboard-read', 'clipboard-write'])
        pg = ctx.new_page(); pg.errs = []
        pg.on('pageerror', lambda e: pg.errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        if init is not None:
            pg.add_init_script("if(!localStorage.getItem('seen')){localStorage.setItem('seen','1');localStorage.setItem('asciibox.diagram',%s)}localStorage.setItem('asciibox.glyphs','0')" % json.dumps(init))
        pg.goto(URL + hash); pg.wait_for_timeout(350)
        geo = pg.evaluate("""(()=>{const s=document.createElement('span');s.textContent='M'.repeat(10);ed.append(s);const w=s.getBoundingClientRect().width/10;s.remove();const r=ed.getBoundingClientRect();return {cw:w,x:r.left,y:r.top}})()""")
        pg.xy = lambda r, c: (geo['x'] + (c + .5) * geo['cw'], geo['y'] + r * 20 + 10)
        pg.rows = lambda: pg.evaluate("document.getElementById('out').textContent").split('\n')
        pg.status = lambda: pg.evaluate("document.getElementById('st').textContent")
        pg.clip = lambda: pg.evaluate("navigator.clipboard.readText()")
        pg.setclip = lambda t: pg.evaluate("t => navigator.clipboard.writeText(t)", t)
        pg.stored = lambda: pg.evaluate("localStorage.getItem('asciibox.diagram')")
        pg.click_at = lambda r, c: pg.mouse.click(*pg.xy(r, c))
        pg.dbl_at = lambda r, c: pg.mouse.dblclick(*pg.xy(r, c))
        return pg

    # 1. raw text paste inside a box
    pg = page()
    pg.setclip('hello\nworld\n'); pg.click_at(1, 2); pg.keyboard.press('Control+v'); pg.wait_for_timeout(150)
    check(pg.rows()[1][2:7] == 'hello' and pg.rows()[2][1:6] == 'world', 'Ctrl+V of raw text inside a box types it (multi-line, trailing newline ignored)', pg.rows()[0:5])
    pg.click_at(3, 2); pg.setclip('x' * 30); pg.keyboard.press('Control+p'); pg.wait_for_timeout(250)
    check(pg.rows()[3][2:14] == 'x' * 12 and pg.rows()[3][15] == '|' and 'clipped' in pg.status(), 'Ctrl+P of too long text is clipped to the box and says so', (pg.rows()[3], pg.status()))
    pg.click_at(14, 5); pg.setclip('just text'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(150)
    check('not a diagram' in pg.status(), 'raw text with the cursor outside any box: explanatory message', pg.status())
    pg.setclip('+-+\n| |\n+-+'); pg.click_at(13, 30); pg.keyboard.press('Control+v'); pg.wait_for_timeout(150)
    check(pg.rows()[13][30:33] == '+-+', 'a valid diagram on the clipboard is still pasted as a diagram', pg.rows()[12:17])
    check(pg.errs == [], 'no page errors', pg.errs)

    # 2. double-click on the canvas pastes
    pg = page(); pg.setclip('+--+\n|  |\n+--+')
    pg.dbl_at(14, 40); pg.wait_for_timeout(250)
    check(pg.rows()[14][40:44] == '+--+', 'double-click on empty canvas pastes a diagram at that cell', pg.rows()[13:18])
    pg.setclip('typed\nin box'); pg.dbl_at(2, 3); pg.wait_for_timeout(250)
    check(pg.rows()[2][3:8] == 'typed' and pg.rows()[3][1:7] == 'in box', 'double-click inside a box pastes raw text into it', pg.rows()[0:5])

    # 3. double-click on a box top border copies the box
    pg = page(); pg.setclip('previous')
    pg.dbl_at(7, 10); pg.wait_for_timeout(250)
    check(pg.clip().rstrip('\n') == CONTAINER, 'double-click on a top border copies that box with its children and internal link, from the origin', pg.clip())
    check(pg.status().startswith('copied box (3 boxes, 1 link)'), 'and shows a message', pg.status())
    pg.dbl_at(0, 5); pg.wait_for_timeout(250)
    check(pg.clip().rstrip('\n') == '\n'.join(rows[0:5]) and pg.status().startswith('copied box (1 box, 0 links)'), 'a simple box is copied alone', (pg.clip(), pg.status()))
    pg.dbl_at(8, 5); pg.wait_for_timeout(200)
    check(pg.clip().rstrip('\n') == '+---+\n| A |\n+---+', 'a nested box copies only itself', pg.clip())

    # 4. Backspace removes a focused box / link
    pg = page(); pg.click_at(0, 5); pg.keyboard.press('Backspace'); pg.wait_for_timeout(100)
    check(pg.rows()[0].strip() == '' and pg.rows()[1].strip() == '', 'Backspace on a box border removes the box', pg.rows()[0:5])
    pg.evaluate("document.getElementById('undo').click()"); pg.wait_for_timeout(100)
    pg.click_at(9, 10); pg.keyboard.press('Backspace'); pg.wait_for_timeout(100)
    check('>' not in pg.rows()[9] and '| A |' in pg.rows()[9] and '| B |' in pg.rows()[9], 'Backspace on a link removes the link', pg.rows()[8:11])
    pg.click_at(1, 3); pg.keyboard.type('ab'); pg.keyboard.press('Backspace')
    check(pg.rows()[1][3:5] == 'a ' and pg.rows()[0].startswith('+---'), 'Backspace while editing text still just erases a character', pg.rows()[0:3])
    pg.click_at(2, 13); pg.keyboard.type('pq'); pg.keyboard.press('Backspace')
    check(pg.rows()[0].startswith('+-----') and pg.rows()[2][13:15] == 'p ', 'typing up to the border then Backspace erases text and does NOT delete the box', pg.rows()[0:4])
    pg.keyboard.press('ArrowRight'); pg.keyboard.press('Backspace'); pg.wait_for_timeout(100)
    check(pg.rows()[0].strip() == '', 'after moving the cursor with arrows (not typing), Backspace on the border deletes the box', pg.rows()[0:3])

    # 5. #gzip: hash
    HASHED = '+------+\n| héé  |\n+------+'
    pg = page(init='+-+\n| |\n+-+', hash='#gzip:' + b64(HASHED))
    check('\n'.join(pg.rows()).strip() == HASHED, 'a #gzip: hash is shown instead of the stored diagram', pg.rows())
    check(pg.stored() == '+-+\n| |\n+-+', 'and it is not written to localStorage by merely displaying it', pg.stored())
    pg.click_at(1, 2); pg.keyboard.type('Z'); pg.wait_for_timeout(100)
    check(pg.stored().count('Z') == 1 and pg.evaluate("location.hash") == '', 'the first modification goes to localStorage and clears the hash', (pg.stored(), pg.evaluate("location.hash")))
    pg.reload(); pg.wait_for_timeout(300)
    check('Z' in '\n'.join(pg.rows()), 'a reload then shows the modified diagram', pg.rows())
    pg = page(init=None, hash='#gzip:' + b64(HASHED))
    check('\n'.join(pg.rows()).strip() == HASHED and 'ASCIIBOX' not in '\n'.join(pg.rows()), 'a #gzip: hash replaces the welcome screen too', pg.rows()[:4])
    pg = page(init='+-+\n| |\n+-+', hash='#gzip:not-valid-gzip!!')
    check('\n'.join(pg.rows()).strip() == '+-+\n| |\n+-+' and 'unreadable' in pg.status(), 'an unreadable #gzip: hash is ignored with a message', (pg.rows()[:3], pg.status()))
    pg = page(); pg.evaluate("location.hash = %s" % json.dumps('gzip:' + b64('+--+\n|!!|\n+--+'))); pg.wait_for_timeout(300)
    check('|!!|' in '\n'.join(pg.rows()), 'changing the hash in a running page (hashchange) loads that diagram', pg.rows()[:4])

    # 6. share
    ctx = br.new_context(viewport={'width': 900, 'height': 600}, permissions=['clipboard-read', 'clipboard-write'])
    pg = page(init='+-----+\n| été |\n+-----+', ctx=ctx)
    pg.click('#share'); pg.wait_for_timeout(300)
    link = pg.clip()
    check(link.startswith(URL + '#gzip:') and 'share link copied' in pg.status(), 'share copies the URL + #gzip: hash and says so', (link[:70], pg.status()))
    got = gzip.decompress(base64.urlsafe_b64decode(link.split('#gzip:')[1] + '==')).decode()
    check(got == '+-----+\n| été |\n+-----+', 'the hash is plain base64url gzip of the diagram (decodes outside the app)', got)
    pg2 = page(init=None, hash=link[len(URL):])
    check('\n'.join(pg2.rows()).strip() == '+-----+\n| été |\n+-----+', 'opening the shared link in a fresh browser profile shows the same diagram', pg2.rows()[:4])
    print('errors:', pg.errs, pg2.errs); fails += len(pg.errs) + len(pg2.errs)
    br.close()
raise SystemExit(fails)
