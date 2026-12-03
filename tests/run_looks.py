import asyncio, sys
from playwright.async_api import async_playwright
import os
S=os.path.dirname(os.path.abspath(__file__))+'/'
THREE=open(S+'t3/node_modules/three/build/three.min.js').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox'])
        pg=await (await b.new_context(viewport={'width':1200,'height':900})).new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.route('**/three.min.js',lambda r:r.fulfill(body=THREE,content_type='application/javascript'))
        await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body='',content_type='text/css'))
        await pg.goto('file://'+S+'index_with_debug_hook.html'); await pg.wait_for_timeout(1500)
        for k,(th,ph,r) in enumerate([(0.75,0.5,None),(2.4,0.4,None),(-0.7,0.6,None),(0.0,1.2,None)]):
            await pg.evaluate(f"()=>{{const t=window.__t;t.cam.th={th};t.cam.ph={ph};}}"); await pg.wait_for_timeout(500)
            await pg.locator('#view').screenshot(path=S+f'lk_{k}.png')
        # scan sweep
        await pg.click('#replay'); await pg.wait_for_timeout(2600)
        await pg.locator('#view').screenshot(path=S+'lk_sweep.png')
        await pg.wait_for_timeout(7500)
        # tour
        await pg.click('#tourBtn'); print('tour btn:',await pg.inner_text('#tourBtn'))
        await pg.wait_for_timeout(9500); await pg.locator('#view').screenshot(path=S+'lk_tour_scan.png')
        await pg.wait_for_timeout(2500)
        for k in range(3):
            await pg.wait_for_timeout(4300)
            await pg.locator('#view').screenshot(path=S+f'lk_tour_{k}.png')
            print('tour',await pg.evaluate("()=>{const t=window.__t.tour();return t?t.i:null}"), await pg.inner_text('#tourBtn'))
        await pg.wait_for_timeout(6000); print('after',await pg.evaluate("()=>window.__t.tour()"), await pg.inner_text('#tourBtn'), await pg.inner_text('#scoreNum'))
        print('errors',errs); await b.close()
asyncio.run(main())
