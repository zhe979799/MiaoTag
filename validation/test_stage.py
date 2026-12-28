"""取配套 HTML 真实下载的配置，整理 LuaTools 目录，运行其入口，交叉检查三个工作模式。"""
from pathlib import Path
import json,ssl,os,tempfile,sys,zipfile
from playwright.sync_api import sync_playwright
from test_system import Board, ROOT
sys.path.insert(0,str(ROOT/'firmware'))
import stage,builder

def test_stage():
    assert builder.generate().encode()==(ROOT/'firmware'/'Prepare.html').read_bytes()
    with tempfile.TemporaryDirectory() as work, sync_playwright() as pw:
        w=Path(work)
        browser=pw.chromium.launch(channel='chrome',headless=True)
        p=browser.new_page(accept_downloads=True)
        events=[]
        p.on('pageerror',lambda e:events.append(str(e)))
        def offline(r):
            if r.request.url.startswith(('file:','blob:')):r.continue_()
            else:events.append(r.request.url);r.abort()
        p.route('**/*',offline)
        p.goto((ROOT/'index.html').as_uri())
        p.locator('[data-tab=settings]').click()
        p.locator('#provision summary').click()
        p.locator('#newKey').click()
        key=p.locator('#key').input_value()
        assert len(key)==32
        q=browser.new_page(accept_downloads=True)
        q.on('pageerror',lambda e:events.append(str(e)))
        q.route('**/*',offline)
        q.goto((ROOT/'firmware'/'Prepare.html').as_uri())
        def save(button,fname,page=p):
            with page.expect_download(timeout=20000) as ev:page.locator('#'+button).click()
            ev.value.save_as(w/fname)
            return w/fname
        for kind in ['ble','signal','remote']:
            ca=None
            if kind=='remote':
                p.locator('#addSht').check()
                p.locator('#simTest').uncheck()
                p.locator('#endpoint').fill('https://unit.invalid/v1/latest')
                ca=w/'ca.crt'
                trusted=ssl.create_default_context().get_ca_certs(binary_form=True)
                assert trusted,'需要系统内置信任库的公开根证书以检验 PEM 格式'
                ca.write_text(ssl.DER_cert_to_PEM_cert(trusted[0]),encoding='ascii')
            elif kind=='signal':
                p.locator('#simTest').check()
            cfg=save('saveDevice',kind+'.lua')
            out=w/kind
            stage.stage(cfg,out,ca)
            directory=out/'LuaTools'
            expected=set(stage.MODULES)|{'device.lua'}
            if ca:expected.add('server_ca.crt')
            assert {x.name for x in directory.iterdir()}==expected
            assert not (directory/'access.json').exists()
            if os.name=='posix':
                assert not (directory/'device.lua').stat().st_mode & 0o077
            b=Board(key,remote=kind=='remote',ca=bool(ca),staged=directory)
            assert b.fake.fly==(kind=='ble')
            assert b.fake.count==(kind=='remote')
            if ca:
                permissions=json.loads(save('access','phone.json').read_text())
                assert json.loads((out/'access.json').read_text())==permissions
                assert b.fake.authorization.decode()=='Bearer '+permissions['upload']
                assert b.keys.read.decode()==permissions['read']
                assert b.unpack(b.fake.post)['hw']=='A8'
            else:assert not (out/'access.json').exists()
            q.locator('#forget').click()
            q.locator('#import').set_input_files(cfg)
            q.locator('#status').filter(has_text='已读取设备配置').wait_for(timeout=3000)
            assert q.locator('#key').input_value()==key
            assert q.locator('input[name=mode]:checked').input_value()==kind
            assert q.locator('#sht').is_checked()==bool(ca)
            assert q.locator('#access').is_visible()==bool(ca)
            if ca:
                downloads=[]
                q.on('download',lambda d:downloads.append(d.suggested_filename))
                def rejected(text):
                    prior=len(downloads)
                    q.locator('#save').click()
                    q.locator('#status.err').wait_for(timeout=2000)
                    assert text in q.locator('#status').inner_text(),(text,q.locator('#status').inner_text())
                    assert len(downloads)==prior
                rejected('需选择')
                for val,err in [(b'-----BEGIN PRIVATE KEY-----','私钥'),
                          (b'-----BEGIN CERTIFICATE-----\nZg==\n-----END CERTIFICATE-----','完整')]:
                    bad=w/('invalid-'+str(len(val))+'.pem')
                    bad.write_bytes(val)
                    q.locator('#ca').set_input_files(bad)
                    rejected(err)
                q.locator('#ca').set_input_files(ca)
                assert json.loads(save('access','desktop.json',q).read_text())==permissions
            path=save('save',kind+'.zip',q)
            target=w/('web-'+kind)
            with zipfile.ZipFile(path) as z:
                assert z.testzip() is None
                assert sorted(z.namelist())==sorted('LuaTools/'+name for name in expected)
                for name in expected:assert (directory/name).read_bytes()==z.read('LuaTools/'+name),name
                z.extractall(target)
            wb=Board(key,remote=kind=='remote',ca=bool(ca),staged=target/'LuaTools')
            assert wb.fake.fly==b.fake.fly and wb.fake.count==b.fake.count
            try:stage.stage(cfg,out,ca)
            except FileExistsError:pass
            else:raise AssertionError('overwrite')
        q.locator('#forget').click()
        assert not q.locator('#key').input_value() and not q.locator('#ca').input_value()
        assert not q.locator('#endpoint').input_value() and not q.locator('#sht').is_checked()
        q.locator('#newKey').click()
        assert len(q.locator('#key').input_value())==32
        q.locator('input[value=remote]').check()
        q.locator('#endpoint').fill('https://unit.invalid:0/v1/latest')
        rejected('HTTPS')
        for width in (320,375,430,760,800,1024):
            q.set_viewport_size(dict(width=width,height=852))
            assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        try:stage.stage(cfg,w/'incomplete')
        except ValueError:pass
        else:raise AssertionError('CA required')
        assert not (w/'incomplete').exists() and not events,events
        browser.close()
        print('PASS browser exports -> matching ZIP & private LuaTools folder -> staged Lua boot. BLE, SIM probe, remote certificate, access tokens, no overwrite.')
if __name__=='__main__':test_stage()
