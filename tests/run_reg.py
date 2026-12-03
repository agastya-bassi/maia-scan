import asyncio, json
from playwright.async_api import async_playwright
exec(open('/tmp/claude-0/-home-claude/1a9f35cf-f2dd-5a6d-b814-a0f18f55ef94/scratchpad/run_views.py').read().split("async def run")[0])
PROJ="""([x,y,z])=>{const t=window.__t;const v=new t.THREE.Vector3(x,y,z);t.camera.updateMatrixWorld();v.project(t.camera);const r=document.getElementById('gl').getBoundingClientRect();return [r.left+(v.x*0.5+0.5)*r.width, r.top+(-v.y*0.5+0.5)*r.height];}"""
async def newpage(b,est,vp=(1200,900),mockon=True):
    pg=await (await b.new_context(viewport={'width':vp[0],'height':vp[1]})).new_page(); pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('console',lambda m: pg.errs.append(m.text) if m.type=='error' else None)
    await pg.route('**/three.min.js',lambda r:r.fulfill(body=THREE,content_type='application/javascript'))
    await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body='',content_type='text/css'))
    if mockon: await pg.add_init_script(mock(est))
    await pg.goto('file://'+S+'index_with_debug_hook.html'); await pg.wait_for_timeout(600); await pg.click('#sCustom')
    for i in range(4): await pg.set_input_files(f'#f{i}',S+f'photos/w{i+1}.jpg')
    await pg.wait_for_timeout(400); await pg.click('#build'); await pg.wait_for_timeout(9500); return pg
STATE="""()=>({fitRowHidden:document.getElementById('fitRow').hidden,flags:[...document.querySelectorAll('#flags .flag b')].map(e=>e.textContent),pins:document.querySelectorAll('.pin').length,status:document.getElementById('capStatus').textContent,sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox'])
        # 1 normal + detector + measure + points + toggle
        pg=await newpage(b,EST)
        print('1 built',json.dumps(await pg.evaluate(STATE)))
        await pg.set_input_files('#detFile',S+'maia-scan/example_detections.json'); await pg.wait_for_timeout(500)
        print('2 detections',json.dumps(await pg.evaluate(STATE)))
        await pg.evaluate("()=>{const t=window.__t;t.cam.th=0.3;t.cam.ph=0.9}"); await pg.wait_for_timeout(300)
        box=await pg.locator('#gl').bounding_box(); await pg.mouse.click(box['x']+5,box['y']+5); await pg.click('#measBtn')
        for pt in ([-1.5,0,-1.0],[1.5,0,-1.0]):
            xy=await pg.evaluate(PROJ,pt); await pg.wait_for_timeout(60); xy=await pg.evaluate(PROJ,pt); await pg.mouse.click(*xy); await pg.wait_for_timeout(150)
        print('3 measure 3.0m ->',await pg.evaluate("()=>[...document.querySelectorAll('.mlabel')].filter(e=>!e.hidden).map(e=>e.textContent)"))
        await pg.click('#measBtn'); await pg.uncheck('#fitWalls'); await pg.wait_for_timeout(700)
        print('4 fit off, built flags still',json.dumps((await pg.evaluate(STATE))['flags']))
        await pg.evaluate("()=>{const t=window.__t;t.cam.th=0.75;t.cam.ph=0.5}"); await pg.wait_for_timeout(300); await pg.locator('#view').screenshot(path=S+'vf_0.png')
        await pg.check('#fitWalls'); await pg.wait_for_timeout(500); await pg.click('#mPts'); await pg.wait_for_timeout(1200); await pg.locator('#view').screenshot(path=S+'vp_0.png')
        print('5 errors',pg.errs)
        # 2 bad wall boxes ignored
        bad=dict(EST); bad['walls']=[{"wall":1,"left":0.4,"right":0.5,"top":0,"bottom":1},{"wall":2,"left":"x","right":1,"top":0,"bottom":1}]
        pg2=await newpage(b,bad); s=await pg2.evaluate(STATE); print('6 bad boxes -> fitRowHidden',s['fitRowHidden'],'errors',pg2.errs)
        # 3 Claude unavailable
        pg3=await newpage(b,EST,mockon=False); s=await pg3.evaluate(STATE); print('7 no Claude -> fitRowHidden',s['fitRowHidden'],'| status:',s['status'],'| errors',pg3.errs)
        await pg3.locator('#view').screenshot(path=S+'vn_0.png')
        # 4 phone width
        pg4=await newpage(b,EST,vp=(400,900)); s=await pg4.evaluate(STATE); print('8 phone scroll',s['sw'],s['cw'],'errors',pg4.errs)
        await pg4.screenshot(path=S+'phone.png',full_page=True)
        await b.close()
asyncio.run(main())
