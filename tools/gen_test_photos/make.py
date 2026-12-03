import asyncio, base64, json
from playwright.async_api import async_playwright
S='/tmp/claude-0/-home-claude/1a9f35cf-f2dd-5a6d-b814-a0f18f55ef94/scratchpad/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox','--allow-file-access-from-files'])
        pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+S+'gen/room.html'); await pg.wait_for_timeout(1500)
        shots=await pg.evaluate('window.__shots'); truth=[]
        for i,s in enumerate(shots):
            open(S+f'photos/w{i+1}.jpg','wb').write(base64.b64decode(s['url'].split(',')[1])); truth.append(s['box']); print(s['box'], [[round(a,2),round(c,2)] for a,c in s['raw']])
        json.dump(truth,open(S+'photos/truth.json','w')); print('errors',errs); await b.close()
asyncio.run(main())
