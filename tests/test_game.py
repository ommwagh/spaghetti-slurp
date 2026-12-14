import asyncio, math
from playwright.async_api import async_playwright
from harness import Run, open_game, shot, g, canvas_point

async def chase(page, seconds, until_level=None, shots=None):
    """Bot: move the real mouse toward the nearest meatball (or the sauce pot)."""
    t = 0; maxlen = 0; levels = set(); shots = shots or {}
    while t < seconds:
        s = await g(page, '({st: G.state, h: G.head, balls: G.balls.map(b => [b.x, b.y]), pot: G.pot && [G.pot.x, G.pot.y], lvl: G.level, len: G.len, obst: G.obst.length})')
        maxlen = max(maxlen, s['len']); levels.add(s['lvl'])
        if until_level and s['lvl'] >= until_level and s['st'] == 'play':
            break
        if s['st'] == 'play':
            h = s['h']
            tgts = [s['pot']] if s['pot'] else s['balls']
            if tgts:
                tx, ty = min(tgts, key=lambda b: (b[0] - h['x']) ** 2 + (b[1] - h['y']) ** 2)
                x, y = await canvas_point(page, tx, ty)
                await page.mouse.move(x, y)
            if s['pot'] and 'pot' in shots and not shots['pot']:
                shots['pot'] = await shot(page, 'slurp_3_saucepot')
            if s['lvl'] >= 2 and s['obst'] and 'lvl2' in shots and not shots['lvl2'] and s['len'] > 140:
                shots['lvl2'] = await shot(page, 'slurp_4_level2')
        await page.wait_for_timeout(60); t += 0.075
    return maxlen, levels

async def make_knot(page, timeout=7):
    """Steer in a tight circle so the long noodle crosses itself."""
    t = 0
    while t < timeout:
        s = await g(page, '({st: G.state, h: G.head})')
        if s['st'] != 'play':
            return s['st']
        h = s['h']; fx, fy = math.cos(h['a']), math.sin(h['a'])
        tx, ty = h['x'] + fx * 8 - fy * 17, h['y'] + fy * 8 + fx * 17
        x, y = await canvas_point(page, tx, ty)
        await page.mouse.move(x, y)
        await page.wait_for_timeout(40); t += 0.05
    return (await g(page, 'G.state'))

async def main():
    run = Run('Spaghetti Slurp')
    async with async_playwright() as p:
        browser, page = await open_game(p, '', run=run)
        run.check('starts on title screen', await g(page, 'G.state') == 'ready')
        await shot(page, 'slurp_1_title')
        x, y = await canvas_point(page, 200, 400)
        await page.mouse.click(x, y)
        await page.wait_for_timeout(150)
        run.check('click starts the game', await g(page, 'G.state') == 'play')
        await page.wait_for_timeout(1500)
        await shot(page, 'slurp_2_start')

        shots = {'pot': None, 'lvl2': None}
        maxlen, levels = await chase(page, 60, until_level=3, shots=shots)
        st = await g(page, '({score: G.score, lvl: G.level, hearts: G.hearts, state: G.state})')
        run.check('noodle grows when eating meatballs', maxlen > 150, maxlen)
        run.check('sauce pot appears after level goal and finishes the level', 2 in levels and shots['pot'], sorted(levels))
        run.check('reached level 3 by playing (levels are beatable)', st['lvl'] >= 3, st)
        run.check('score increases', st['score'] >= 20, st['score'])
        run.check('level 2+ has salt/pepper obstacles', bool(shots['lvl2']))
        await page.wait_for_timeout(1200)
        await shot(page, 'slurp_5_level3')

        # keyboard steering: mouse leaves the canvas, then hold an arrow key pointing to the middle
        await page.mouse.move(2000, 2000)
        await page.evaluate("document.getElementById('c').dispatchEvent(new PointerEvent('pointerleave', {pointerType: 'mouse'}))")
        await page.evaluate("Object.assign(window.__game.head, {x: 200, y: 400}); window.__game.inv = 2")
        await page.keyboard.down('ArrowLeft'); await page.wait_for_timeout(700)
        a = await g(page, 'G.head.a')
        await page.keyboard.up('ArrowLeft')
        diff = abs(math.atan2(math.sin(a - math.pi), math.cos(a - math.pi)))
        run.check('arrow keys steer the noodle', diff < 0.15, round(a, 2))

        # knots
        await page.evaluate("window.__game.len = 700; window.__game.inv = 0; window.__game.hearts = 3")
        hearts0 = await g(page, 'G.hearts')
        st = await make_knot(page)
        run.check('crossing yourself ties a knot', st == 'knot', st)
        run.check('a knot costs one heart', await g(page, 'G.hearts') == hearts0 - 1)
        await page.wait_for_timeout(300)
        await shot(page, 'slurp_6_knot')
        len_before = await g(page, 'G.len')
        for _ in range(4):
            await page.mouse.click(x, y); await page.wait_for_timeout(60)
        await page.wait_for_timeout(100)
        st = await g(page, '({state: G.state, len: G.len})')
        run.check('4 taps wiggle the noodle free (and it shrinks)', st['state'] == 'play' and st['len'] < len_before, st)

        await page.wait_for_timeout(1800)
        await page.evaluate("window.__game.len = 700; window.__game.inv = 0; window.__game.hearts = 1")
        st = await make_knot(page)
        await page.wait_for_timeout(2600)
        st = await g(page, '({state: G.state, best: G.best})')
        run.check('last heart lost -> game over', st['state'] == 'over', st)
        run.check('best score saved', await page.evaluate("localStorage.getItem('slurp_best')") == str(st['best']))
        await shot(page, 'slurp_7_gameover')
        await page.mouse.click(x, y); await page.wait_for_timeout(100)
        run.check('tap returns to title', await g(page, 'G.state') == 'ready')
        await browser.close()

        # ---- phone: real touch drag via Chrome DevTools touch events ----
        browser, page = await open_game(p, '', mobile=True, run=run)
        cdp = await page.context.new_cdp_session(page)
        x, y = await canvas_point(page, 200, 400)
        await page.touchscreen.tap(x, y); await page.wait_for_timeout(200)
        run.check('touch tap starts game', await g(page, 'G.state') == 'play')
        await page.evaluate("Object.assign(window.__game.head, {x: 200, y: 450, a: -Math.PI/2})")
        tx, ty = await canvas_point(page, 360, 450)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': tx, 'y': ty}]})
        for i in range(10):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': tx, 'y': ty + i * 0.1}]})
            await page.wait_for_timeout(50)
        s = await g(page, '({on: G.ptr.on, a: G.head.a})')
        run.check('dragging a finger steers toward it', s['on'] and abs(s['a']) < 0.9, s)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await page.wait_for_timeout(80)
        run.check('lifting the finger stops steering', not await g(page, 'G.ptr.on'))
        await page.wait_for_timeout(500)
        await shot(page, 'slurp_8_phone')
        await browser.close()
    ok = run.summary(); print('ALL GOOD' if ok else 'NEEDS FIXES')

asyncio.run(main())
