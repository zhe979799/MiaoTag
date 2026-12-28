"""用本地演示数据排查移动端溢出并生成使用说明截图，无真实位置或密钥。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
errors=[]
with sync_playwright() as pw:
    c=pw.chromium.launch(channel='chrome',headless=True)
    pg=c.new_page(viewport={'width':393,'height':860},device_scale_factor=1,is_mobile=True)
    pg.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        if r.request.url.startswith('file:'):r.continue_()
        else:errors.append(r.request.url);r.abort()
    pg.route('**/*',route)
    pg.goto((root/'index.html').as_uri())
    pg.locator('#demo').click()
    for tag in ('home','fence','trail'):
        if tag=='trail':
            pg.locator('#toggleTrail').click()
            pg.get_by_text('关闭长时追踪',exact=True).wait_for(timeout=3500)
        if tag!='trail':pg.locator('[data-tab="'+tag+'"]').click()
        if tag=='fence':
            pg.locator('#toggleEco').click()
            pg.get_by_text('恢复标准',exact=True).wait_for(timeout=3500)
        if tag=='fence':
            pg.locator('#homeTag').evaluate("(e)=>window.scrollBy(0,e.getBoundingClientRect().top-98)")
        elif tag=='trail':
            pg.locator('#trailTag').evaluate("(e)=>window.scrollBy(0,e.getBoundingClientRect().top-92)")
        else:pg.evaluate('window.scrollTo(0,0)')
        pg.locator('#toast').wait_for(state='hidden',timeout=8000)
        pg.wait_for_timeout(400)
        assert not pg.evaluate('document.documentElement.scrollWidth>window.innerWidth')
        pg.screenshot(path=root/'visuals'/('Phone-'+tag+'.png'),animations='disabled')
        print('PASS demo',tag)
    assert not errors,errors
    c.close()
