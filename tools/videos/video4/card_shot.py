import sys,asyncio
from playwright.async_api import async_playwright
async def main(src,out):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(device_scale_factor=3,viewport={'width':420,'height':900})
        await pg.goto('file://'+src); await pg.wait_for_timeout(600)
        await pg.locator('.c').screenshot(path=out,omit_background=True)
        await b.close()
asyncio.run(main(sys.argv[1],sys.argv[2]))
