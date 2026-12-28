"""用离线 Chrome 检验窄屏、桌面、局部剖切、预算和焊盘页面。"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

base=Path(__file__).resolve().parents[1]

def page(browser,w,h,path,errors):
    p=browser.new_page(viewport={'width':w,'height':h},offline=True)
    p.set_default_timeout(24000)
    p.on('pageerror',lambda error:errors.append(str(error)))
    p.on('requestfailed',lambda req:errors.append(req.url[:150]))
    p.goto((base/path).as_uri(),timeout=45000)
    return p

def fits(p,w):
    width=p.evaluate('document.documentElement.scrollWidth')
    assert width==w,(p.url,w,width)

def choose(p,key,value):
    control=p.locator(f'[data-{key}="{value}"]')
    control.click()
    assert control.get_attribute('aria-pressed')=='true',(key,value)

def viewer(p,w):
    p.locator('#section-view').wait_for()
    assert p.evaluate('ready && gl.getError()===gl.NO_ERROR')
    fits(p,w)
    for name in ['MoonC','Mini','pair']:choose(p,'device',name)
    for mode in ['open','boards','split','skin','cable']:
        choose(p,'mode',mode)
        assert p.evaluate('gl.getError()===gl.NO_ERROR && !canvas.hidden')
    for expected in ('插上线头','拔出线头'):
        p.locator('#plug').click()
        assert p.locator('#plug').inner_text()==expected
    for view in ['bottom','top','side','default']:choose(p,'view',view)
    p.locator('#scene').press('+')
    assert p.locator('#zoomOut').inner_text()=='108%'
    p.locator('#reset').click()
    assert p.locator('#zoomOut').inner_text()=='100%'
    for direction in ['1','0']:
        choose(p,'plane',direction)
        for tag in ('Mini','MoonC'):
            fig=p.locator('#cutView'+tag)
            words=fig.get_attribute('aria-label')
            assert '插座' in words and '主板' in words and '充电板' in words, words
            # 检查三角形真实填色，避免仅通过文本测试。
            has_both=fig.evaluate("""el=>{
              const a=el.getContext('2d').getImageData(0,0,el.width,el.height).data
              let main=0,sub=0
              for(let i=0;i<a.length;i+=4){
                if(a[i]==18&&a[i+1]==116&&a[i+2]==94)main++
                if(a[i]==194&&a[i+1]==80&&a[i+2]==43)sub++
              }
              return main>2400&&sub>800
            }""")
            assert has_both,(tag,direction)
        p.locator('#toMid').click()
        assert '0.0 mm' in p.locator('#atMoonC').inner_text()
        if direction=='0':
            for tag in ('Mini','MoonC'):
                desc=p.locator('#cutView'+tag).get_attribute('aria-label')
                assert '电池包' in desc and '充电板' not in desc
        p.locator('#cutMini').press('ArrowRight')
        assert '0.1 mm' in p.locator('#atMini').inner_text()
        p.locator('#toUSB').click()
        assert '插座' in p.locator('#cutViewMini').get_attribute('aria-label')
    for pic in ('Wear','OnCat','Profile','Pair','Wired'):
        choose(p,'picture',pic)
        assert p.locator('#wear').evaluate('async i=>{await i.decode();return i.naturalWidth>1000&&i.src===document.getElementById("full").href}')
    for fixed,amount,limit in (('300','146.14','7.67'),('600','148.64','5.29'),('1200','153.64','0.53')):
        p.locator('#fixed').fill(fixed)
        assert amount in p.locator('#price').inner_text()
        assert limit in p.locator('#max').inner_text()
    p.locator('#variable').fill('-1')
    assert p.locator('#price').inner_text()=='请检查金额'
    fits(p,w)
    print('PASS  viewport',w,'3D, plug, sections, gallery, budget',flush=True)

def nets(p,w):
    for side in ('top','bottom'):
        choose(p,'side',side)
        for net,count in [('DOCK5',4),('CC1',3),('CC2',3),('GND',12),('all',22)]:
            choose(p,'net',net)
            n=count if side=='top' else (4 if net in ('GND','all') else 0)
            assert p.locator('#pins circle').count()==p.locator('#rows tr').count()==n,(side,net,n)
            if n:
                p.locator('#pins circle').first.click()
                assert 'mm' in p.locator('#inspect').inner_text()
            fits(p,w)
    print('PASS  viewport',w,'PCB pad inspection',flush=True)

if __name__=='__main__':
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.environ.get('MIAO_BROWSER','chrome'),headless=True,
            args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        try:
            for w,h in [(390,862),(1200,885)]:
                for path,test in [('Start.html',viewer),('hardware/USB/Board.html',nets)]:
                    p=page(browser,w,h,path,errors)
                    try:test(p,w)
                    finally:p.close()
                assert not errors,errors
            p=browser.new_page(viewport={'width':360,'height':820},offline=True)
            p.add_init_script('window.DecompressionStream = undefined')
            p.goto((base/'Start.html').as_uri())
            p.locator('#static').wait_for()
            assert p.locator('#scene').is_hidden() and p.locator('#static').evaluate('i=>i.naturalWidth>1000')
            fits(p,360)
            print('PASS  non-WebGL fallback')
        finally:browser.close()
