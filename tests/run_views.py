import asyncio, json, sys
from playwright.async_api import async_playwright
import os
S=os.path.dirname(os.path.abspath(__file__))+'/'
THREE=open(S+'t3/node_modules/three/build/three.min.js').read()
truth=json.load(open(S+'photos/truth.json'))
EST={"roomType":"living room","lengthM":4.6,"widthM":3.8,"heightM":2.6,"confidence":"medium","basis":"Scaled from the door and window.","floorColor":"#a8825c",
 "walls":truth,"features":[{"type":"window","wall":1,"xFrac":0.3,"widthM":1.5,"heightM":1.3},{"type":"door","wall":2,"xFrac":0.72,"widthM":0.95,"heightM":2.05}],
 "defects":[{"wall":4,"xFrac":0.78,"yFrac":0.88,"severity":"warn","title":"Possible stain","text":"Light patch near the ceiling. Check for a leak."}],
 "scores":{"structure":84,"surfaces":78,"safety":80,"daylight":90}}
def mock(est): return "window.claude={use:async(n)=>n==='sample'?{limits:async()=>({images:{maxCount:4}}),json:async()=>("+json.dumps(est)+")}:null};"
async def run(page,prefix,est=EST,views=((0.75,0.5),(2.4,0.35),(-0.6,0.95)),photos=(1,2,3,4),fit=None,pts=False):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox'])
        pg=await (await b.new_context(viewport={'width':1200,'height':900})).new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.route('**/three.min.js',lambda r:r.fulfill(body=THREE,content_type='application/javascript'))
        await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body='',content_type='text/css'))
        await pg.add_init_script(mock(est)); await pg.goto('file://'+S+page); await pg.wait_for_timeout(700)
        await pg.click('#sCustom')
        for i in photos: await pg.set_input_files(f'#f{i-1}',S+f'photos/w{i}.jpg')
        await pg.wait_for_timeout(500); await pg.click('#build'); await pg.wait_for_timeout(9500)
        print(prefix,'status:',await pg.inner_text('#capStatus'),'| fitRow hidden:',await pg.evaluate("(document.getElementById('fitRow')||{hidden:'n/a'}).hidden"))
        if fit is False: await pg.uncheck('#fitWalls'); await pg.wait_for_timeout(600)
        if pts: await pg.click('#mPts'); await pg.wait_for_timeout(1200)
        for k,(th,ph) in enumerate(views):
            await pg.evaluate(f"()=>{{const t=window.__t;t.cam.th={th};t.cam.ph={ph};}}"); await pg.wait_for_timeout(350)
            await pg.locator('#view').screenshot(path=S+f'{prefix}_{k}.png')
        print(prefix,'errors',errs); await b.close()
if __name__=='__main__':
    asyncio.run(run(sys.argv[1],sys.argv[2],pts=len(sys.argv)>3))
