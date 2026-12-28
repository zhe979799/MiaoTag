"""把无密钥的 A5 应用层脚本和设备页中共用的校验函数内联到离线向导。"""
from pathlib import Path
import base64, json, re, sys, zlib
from stage import MODULES, SCHEMA
APP=Path(__file__).resolve().parent
BASE=APP.parent

def generate():
    src=(BASE/'index.html').read_text(encoding='utf-8')
    template=(APP/'prepare.tpl').read_text(encoding='utf-8')
    def portion(first,last):
        i=src.index(first)
        return src[i:src.index(last,i)]
    css=portion(':root{','nav{background:')
    logo=portion('<div class="brand">','<nav aria-label=')
    shared=portion('const utf=new TextEncoder()', 'async function seal(')+portion('function endpoint(optional=false)','function showError(')
    shared=shared.replace("goto('settings');",'')
    def encode(buf):
        return base64.b64encode(buf).decode('ascii')
    files=[]
    for n in MODULES:
        raw=(APP/n).read_bytes()
        files.append([n,len(raw),zlib.crc32(raw),encode(zlib.compress(raw,9)[2:-4])])
    version=re.search('VERSION="([0-9.]+)"',(APP/'main.lua').read_text(encoding='utf-8'))[1]
    for k,value in {'BASECSS':css,'LOGO':logo,'SHARED':shared,'VERSION':version,
          'BOARD':encode((BASE/'hardware/Main/PCB-top.png').read_bytes()),
          'SOURCES':json.dumps(files,separators=(',',':')),
          'SCHEMA':json.dumps('^(?:'+SCHEMA.pattern+')$')}.items():
        assert '{{'+k+'}}' in template
        template=template.replace('{{'+k+'}}',value)
    return template

if __name__=='__main__':
    data=generate().encode('utf-8')
    output=APP/'Prepare.html'
    if '--check' in sys.argv:assert data==output.read_bytes(),'需要执行 python3 firmware/builder.py 同步应用层脚本'
    else:output.write_bytes(data)
    print('PASS Prepare.html',len(data),'bytes,',len(MODULES),'public firmware files')

