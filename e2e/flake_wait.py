import json, sys
from playwright.sync_api import sync_playwright
rows = ['+---+', '| A |', '+---+', '', '', '        +---+', '        | B |', '        +---+', '', '']
diagram = '\n'.join(rows)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 25
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for i in range(N):
        ctx = b.new_context(viewport={'width': 700, 'height': 500}); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
        pg.add_init_script("localStorage.getItem('seen') || (localStorage.setItem('seen','1'), localStorage.setItem('asciibox.diagram', %s), localStorage.setItem('asciibox.glyphs','0'))" % json.dumps(diagram))
        pg.goto('file:///tmp/u2/index.html'); pg.wait_for_timeout(300)
        geo = pg.evaluate("""(()=>{const s=document.createElement('span');s.textContent='M'.repeat(10);ed.append(s);const w=s.getBoundingClientRect().width/10;s.remove();const r=ed.getBoundingClientRect();return {cw:w,x:r.left,y:r.top}})()""")
        xy = lambda r, c: (geo['x'] + (c + .5) * geo['cw'], geo['y'] + r * 20 + 10)
        out = lambda: pg.evaluate("document.getElementById('out').textContent").rstrip('\n')
        def drag(a, z, steps=10):
            pg.mouse.move(*xy(*a)); pg.mouse.down(); pg.mouse.move(*xy(*z), steps=steps); pg.mouse.up(); pg.wait_for_timeout(150)
        drag((2, 2), (6, 8))
        head = [(r, l.index('>')) for r, l in enumerate(out().split('\n')) if '>' in l][0]
        pg.mouse.click(*xy(*head)); pg.keyboard.press('Control+z')
        drag((5, 10), (5, 20))
        pg.mouse.click(*xy(0, 2)); pg.keyboard.press('Delete'); pg.wait_for_timeout(150)
        before_out, before_st = out(), pg.evaluate("localStorage.getItem('asciibox.diagram')")
        pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(300)
        after_out, after_st = out(), pg.evaluate("localStorage.getItem('asciibox.diagram')")
        if not (before_out == before_st == after_out == after_st) or errs:
            bad += 1
            print(f'--- run {i}: MISMATCH  errs={errs}')
            for k, v in (('before out', before_out), ('before stored', before_st), ('after out', after_out), ('after stored', after_st)): print(f'  {k:14}: {v!r}')
        ctx.close()
    b.close()
print(f'{bad} bad of {N}')
