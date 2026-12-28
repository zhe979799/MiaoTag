"""Offline exploded model, live STEP sections and static fallback. No camera, external sites or hardware."""
from pathlib import Path
from playwright.sync_api import sync_playwright

page_url=(Path(__file__).resolve().parents[1]/'Start.html').as_uri()

def trial(browser, width, height, offline_gl=False):
    page=browser.new_page(viewport={'width':width,'height':height}, device_scale_factor=1)
    errors=[]
    page.on('pageerror', lambda err:errors.append(str(err)))
    page.on('requestfailed',lambda req:errors.append(req.url[:120]))
    page.on('request',lambda req: errors.append(req.url[:120]) if req.url.startswith(('http:','https:')) else None)
    if offline_gl:
        page.add_init_script('''const oldCtx=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(k,...args){return k==='webgl2'?null:oldCtx.call(this,k,...args)}''')
    page.goto(page_url)
    page.wait_for_function('document.body.dataset.ready')
    assert page.locator('body').get_attribute('data-ready')==('static' if offline_gl else '3d')
    def state():
        page.wait_for_function("document.documentElement.scrollWidth<=window.innerWidth")
        if not offline_gl:
            page.wait_for_function('!drawPending')
            assert page.evaluate('gl.getError()')==0
        else:
            page.wait_for_function('document.querySelector("#still").naturalWidth>0')
    titles=[]
    for mode in ['pcb','wire','case','strap','usb','explode']:
        tab=page.locator(f'[data-mode="{mode}"]')
        tab.click()
        state()
        assert tab.get_attribute('aria-pressed')=='true'
        titles.append(page.locator('#topic').text_content())
        if not offline_gl:
            assert page.locator('#split').is_enabled()==(mode in ('case','explode','pcb'))
    assert len(set(titles))==6
    if not offline_gl:
        assert page.evaluate('rows.some(r=>r.name==="Power")&&rows.some(r=>r.name==="Core")')
        canvas=page.locator('#scene')
        before=canvas.screenshot()
        canvas.press('ArrowLeft')
        state()
        assert canvas.screenshot()!=before
        page.locator('#split').press('Home')
        assert page.locator('[data-mode=case]').get_attribute('aria-pressed')=='true'
        page.locator('#split').press('End')
        assert page.locator('[data-mode=explode]').get_attribute('aria-pressed')=='true'
        page.locator('[data-view="s"]').click()
        state()
    images=[]
    for axis,at in [('x','22.95'),('x','8.25'),('y','9.4'),('y','19.5')]:
        page.locator(f'[data-{axis}="{at}"]').click()
        page.wait_for_function('pos=>document.querySelector("#slice").dataset.position===pos',
                               arg=axis.upper()+format(float(at),'.2f'))
        images.append(page.locator('#slice').screenshot())
    assert len(set(images))==4
    page.locator('#station').press('ArrowLeft')
    page.wait_for_function('document.querySelector("#slice").dataset.position==="Y19.45"')
    page.evaluate('''async ()=>{for(const img of document.querySelectorAll("img")){img.loading="eager";await img.decode()}}''')
    state()
    page.close()
    assert not errors,errors
    print('PASS', width, 'static' if offline_gl else '3D', '6 views, 4 section presets, slider, local images, no external requests')

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'],headless=True)
        for params in [(1390,920),(390,844),(375,812,True)]:
            trial(browser,*params)
        browser.close()
