"""用本地 Chrome 实际渲染 STEP 预览，检查 8 个视图、两种织带、压合状态和窄屏。"""
from pathlib import Path
import sys,hashlib
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def test_view():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1250,'height':829},device_scale_factor=1)
        err=[]
        page.on('pageerror',lambda e:err.append(str(e)))
        def offline(r):
            if r.request.url.startswith('file:'):r.continue_()
            else:err.append(r.request.url);r.abort()
        page.route('**/*',offline)
        page.goto((root/'case/Preview.html').as_uri())
        try:page.locator('#msg').wait_for(state='hidden',timeout=9000)
        except:print(err,page.locator('#msg').text_content());raise
        assert not err,err
        def snap(k):
            cnt=page.evaluate("""() => {
            let pix=new Uint8Array(canvas.width*canvas.height*4);
            gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pix);
            let used=0;for(let i=0;i<pix.length;i+=16) if(pix[i]<222||pix[i+1]<221) used++;
            return [4*used/canvas.width/canvas.height,gl.getError()]}""")
            assert .025<cnt[0]<.88 and cnt[1]==0,(k,cnt)
            b=page.locator('canvas').screenshot()
            if '--capture' in sys.argv:(Path(sys.argv[sys.argv.index('--capture')+1])/(str(k)+'.png')).write_bytes(b)
            return hashlib.sha256(b).digest()
        seen=set()
        for i in range(8):
            page.locator('#tools button').nth(i).click()
            assert page.locator('#tools button[aria-pressed=true]').count()==1
            seen.add(snap(i))
            if i==1:
                page.locator('#band').select_option('12')
                seen.add(snap('wide'))
            if i==6:
                page.get_by_text('压合',exact=True).click()
                seen.add(snap('seated'))
        assert len(seen)==10,len(seen)
        page.locator('#tools button').first.click()
        page.set_viewport_size({'width':360,'height':800})
        page.wait_for_timeout(280)
        snap('mobile')
        assert not page.evaluate('document.documentElement.scrollWidth>window.innerWidth')
        assert not err,err
        if '--capture' in sys.argv:page.screenshot(path=Path(sys.argv[sys.argv.index('--capture')+1])/'phone.png')
        browser.close()
        print('PASS WebGL — eight views, 12 mm carrier, seated pose, 360px phone, all offline')
if __name__=='__main__':test_view()
