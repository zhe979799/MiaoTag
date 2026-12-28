"""入口页面在无网络的 Chrome 中与重算的预算、日程和累计耗电逐项对照。"""
from pathlib import Path
from openpyxl import load_workbook
from playwright.sync_api import sync_playwright
import csv,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'design'))
import start

def run():
    assert (root/'Start.html').read_text()==start.render()
    book=load_workbook(root/'design/Budget.xlsx',data_only=True,read_only=True)
    def rows(name):
        with (root/'design'/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
    daily,home,search=map(rows,['Day.csv','Home.csv','Usable-search.csv'])
    capture=None
    if '--capture' in sys.argv:
        capture=Path(sys.argv[sys.argv.index('--capture')+1]);capture.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True)
        page=b.new_page(viewport={'width':1300,'height':865},device_scale_factor=1)
        issues=[]
        page.set_default_timeout(5000)
        page.on('pageerror',lambda e:issues.append(str(e)))
        def offline(r):
            if r.request.url.startswith('file:'):r.continue_()
            else:issues.append(r.request.url);r.abort()
        page.route('**/*',offline)
        page.goto((root/'Start.html').as_uri())
        assert not issues,issues
        def widthcheck(n):
            dx=page.evaluate('document.documentElement.scrollWidth-window.innerWidth')
            assert dx<=0,(n,dx)
        for n in [1300,1024,822,801,800,488,390,320]:
            page.set_viewport_size({'width':n,'height':865})
            widthcheck(n)
            if capture and n in (1300,390,320):page.screenshot(path=capture/('start'+str(n)+'.png'),full_page=(n==1300))
        for btn in page.locator('[data-view]').all():
            btn.click()
            page.locator('#pic').evaluate('i=>i.decode()')
            assert page.locator('#pic').evaluate('i=>i.naturalWidth')>=1000
            assert page.locator('#big').get_attribute('href')=='visuals/'+btn.get_attribute('data-view')+'.png'
            assert page.locator('[data-view][aria-pressed=true]').count()==1
            widthcheck(320)
        def text(id):return page.locator('#'+id).text_content()
        def money(k,amt):
            v=text(k)
            assert v=='¥'+format(amt,',.2f'),(k,v,amt)
        def check(row,sheet='选型'):
            if sheet=='选型':
                qty,pcba,spare,grand,price=[book[sheet][f'{c}{row}'].value for c in 'BCDEF']
            else:
                label,qty,pcba,spare,grand,price=[book[sheet][f'{c}{row}'].value for c in 'AEGHJK']
                page.select_option('#batch',str(['单板加边','两列两行','两列三行'].index(label)))
            page.fill('#qty',str(qty))
            assert text('units')==f'{pcba} 块 / {spare} 块'
            money('price',price);money('grand',grand)
            widthcheck(320)
        check(9)
        assert '96 台' in text('suggest')
        money('room',45.06)
        for row in range(10,23):check(row)
        for row in range(8,26):check(row,'试制')
        page.click('#reset')
        page.check('#own');check(24);page.uncheck('#own')
        page.check('#xray');check(25);page.uncheck('#xray')
        page.fill('#battery','53');check(26)
        page.fill('#battery','43');page.fill('#fees','2162');check(27)
        page.fill('#battery','53');page.check('#xray');check(28)
        page.click('#reset')
        page.fill('#qty','85');money('price',154.85)
        assert text('units')=='90 块 / 0 块'
        page.fill('#qty','88');money('price',152.19)
        assert '四拼' in text('cheapest')
        page.click('[data-plan="1"]');money('price',151.29)
        assert text('units')=='88 块 / 0 块' and page.input_value('#batch')=='1'
        page.click('#reset')
        page.fill('#module','50');money('price',152.04)
        page.click('#reset')
        page.fill('#qty','1');page.click('[data-plan="0"]');money('price',1221.27)
        page.fill('#module','47');money('price',1223.37)
        for id,v in [('qty','0'),('qty','4.5'),('fees','-1'),('battery',''),('battery','43.913')]:
            page.fill('#'+id,v);assert text('price')=='—' and page.is_hidden('#compare');page.click('#reset')
            money('price',147.84)
        page.fill('#qty','10000');page.fill('#fees','999999');page.fill('#battery','9999')
        assert '一万台内' in text('suggest');widthcheck(320)
        page.click('#reset')
        def results(k):return [float(t.split()[0]) for t in page.locator('#'+k+' .bar b').all_text_contents()]
        assert results('daily')==[float(daily[i][-1]) if i!=-1 else float(home[0][11]) for i in [4,9,-1,15,16,17]]
        for h in range(5):
            page.select_option('#home',str(h))
            assert results('daily')[2]==float(home[h][11])
        for v in [3,2,1,0]:
            page.select_option('#health',str(v))
            assert abs(results('daily')[1]-215*(.65+.05*v)*24/float(daily[9][-2]))<.015
            for delta in (0,5):
                page.select_option('#net',str(delta))
                for ok in [1,0]:
                    page.select_option('#reply',str(ok))
                    expect=[(int(search[i+delta][v+1])+18)//36/100 for i in ([0,1,2,3] if ok else [0,1,4])]
                    assert results('hunt')==expect,(results('hunt'),expect)
                    widthcheck(320)
        assert not issues,issues
        b.close()
    book.close()
    print('PASS offline Start.html · 8 viewport widths, 6 CAD views, 37 workbook cases, non-multiple quantities, cheaper 4-up and spare module charges, four usable capacities, five home settings and 16 search conditions')
if __name__=='__main__':run()
