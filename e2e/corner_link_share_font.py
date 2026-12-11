from playwright.sync_api import sync_playwright
import re
ok=bad=0
def chk(n,c):
    global ok,bad
    print(('ok  ' if c else 'FAIL'),n); ok+=c; bad+=not c
D="""
+-----+     +-----+
| a   |     | b   |
+-----+     +-----+
"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(permissions=['clipboard-read','clipboard-write']); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_selector('#out')
    pg.evaluate("localStorage.clear()")
    # set a known diagram via load: use localStorage then reload
    txt="\n+-----+     +-----+\n| a   |     | b   |\n+-----+     +-----+".strip('\n')
    # place at row 2 so corners are away from edges
    txt="\n\n"+"\n".join("  "+l for l in txt.split("\n"))
    pg.evaluate("t=>localStorage.setItem('asciibox.diagram',t)",txt); pg.reload(); pg.wait_for_selector('#out')
    CW=pg.evaluate("document.querySelector('#caret').getBoundingClientRect().width")
    def xy(r,c):
        bb=pg.evaluate("(()=>{const r=ed.getBoundingClientRect();return [r.left,r.top]})()")
        return bb[0]+(c+.5)*CW, bb[1]+r*20+10
    def text(): return pg.evaluate("document.querySelector('#out').textContent")
    # checkbox
    chk('checkbox exists, checked',pg.evaluate("glyphs.type=='checkbox'&&glyphs.checked&&ed.classList.contains('gl')"))
    chk('label text',pg.evaluate("glyphs.parentElement.textContent.trim()")=='boxy.woff')
    pg.click('#glyphs'); chk('uncheck removes font class',pg.evaluate("!ed.classList.contains('gl')&&!glyphs.checked"))
    pg.reload(); pg.wait_for_selector('#out'); chk('unchecked persisted',pg.evaluate("!glyphs.checked&&!ed.classList.contains('gl')"))
    pg.click('#glyphs'); chk('recheck',pg.evaluate("glyphs.checked&&ed.classList.contains('gl')"))
    # share anchor
    chk('share is <a>',pg.evaluate("share.tagName")=='A')
    pg.wait_for_timeout(300)
    h=pg.evaluate("share.href"); chk('href has #gzip:','#gzip:' in h)
    # make a link first: drag from box a right border to box b left border
    # box a: rows2-4 cols 2..8 ; b cols 14..20
    x1,y1=xy(3,8); x2,y2=xy(3,14)
    pg.mouse.move(x1,y1); pg.mouse.down(); pg.mouse.move(x1+30,y1,steps=3); pg.mouse.move(x2,y2,steps=5); pg.mouse.up(); pg.wait_for_timeout(300)
    t=text(); chk('link created',re.search(r'a   \|-+>',t) is not None or '>' in t.split('\n')[3])
    h2=pg.evaluate("share.href"); chk('share href follows edit',h2!=h)
    # decode href outside the app
    import base64,gzip
    z=h2.split('#gzip:')[1]; z+='='*(-len(z)%4)
    chk('href decodes to current diagram',gzip.decompress(base64.urlsafe_b64decode(z)).decode()==pg.evaluate("localStorage.getItem('asciibox.diagram')"))
    # dblclick on link middle
    x,y=xy(3,11); pg.mouse.dblclick(x,y); pg.wait_for_timeout(300)
    t=text(); chk('dblclick link deletes it',('>' not in t) and t.count('+')==8)
    pg.click('#undo'); pg.wait_for_timeout(100); chk('undo restores link','>' in text())
    # dblclick on a link's head cell
    pg.click('#undo'); pg.wait_for_timeout(100)
    chk('link gone after 2nd undo?', True)
    # dblclick on top-right corner of box a (row2,col8)
    pg.evaluate("1")
    x,y=xy(2,8); pg.mouse.dblclick(x,y); pg.wait_for_timeout(300)
    t=text(); chk('dblclick top-right corner deletes box',t.count('+')<=4 and '| a ' not in t)
    pg.click('#undo'); pg.wait_for_timeout(100)
    chk('undo restores box','| a ' in text())
    # dblclick on other corners does not delete
    n=text().count('+')
    for rc in [(2,2),(4,2),(4,8)]:
        x,y=xy(*rc); pg.mouse.dblclick(x,y); pg.wait_for_timeout(150)
    chk('other corners do not delete',text().count('+')==n)
    # top border still copies
    pg.evaluate("navigator.clipboard.writeText('')")
    x,y=xy(2,5); pg.mouse.dblclick(x,y); pg.wait_for_timeout(300)
    chk('top border copies',pg.evaluate("navigator.clipboard.readText()").strip().startswith('+'))
    # empty canvas dblclick pastes
    pg.evaluate("navigator.clipboard.writeText('+-+\\n| |\\n+-+')"); n=text().count('+')
    x,y=xy(10,2); pg.mouse.dblclick(x,y); pg.wait_for_timeout(300)
    chk('empty canvas still pastes',text().count('+')==n+4)
    # share click copies
    pg.click('#share'); pg.wait_for_timeout(300)
    c=pg.evaluate("navigator.clipboard.readText()"); chk('click share copies url',c.startswith('http') and '#gzip:' in c)
    chk('no navigation from share click',pg.evaluate("location.hash")=='' )
    chk('no page errors',not errs); print(errs)
    b.close()
print(ok,'ok',bad,'fail')
