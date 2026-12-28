"""将本版的预算、轨迹积分和 CAD 数据静态打包，离线页面不读取本机其他文件。"""
from pathlib import Path
from openpyxl import load_workbook
import json,csv,sys
d=Path(__file__).resolve().parent
def render():
    book=load_workbook(d/'Budget.xlsx',data_only=True,read_only=True)
    q=book['单台']
    r=book['选型']
    raw=book['试制']
    hardware={k:q[f'B{i}'].value for i,k in ((7,'bare'),(9,'xray'),(11,'pcba'),(12,'pack'),(13,'cellular'),(14,'ble'),(15,'sat'),(20,'sim'),(21,'access'))}
    hardware.update(chip=book["贴片料"]["E5"].value,fixed=book['批费']['B13'].value,margin=r['H5'].value,goal=r['E5'].value)
    panels=[[raw[f'{k}{j}'].value for k in 'ABCD'] for j in range(8,11)]
    def read(file):
        with (d/file).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
    size=json.loads((d/'size.json').read_text())
    life=[book['续航'][f'K{n}'].value for n in range(8,27)]
    home=[float(row[10]) for row in read('Home.csv')]
    trail=[[int(n)/3600 for n in row[1:]] for row in read('Usable-search.csv')]
    spec=dict(price=hardware,panels=panels,life=life,nap=home,trail=trail,mah=size['Moon']['mAh'])
    book.close()
    data=json.dumps(spec,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    tpl=(d/'start.tpl').read_text()
    tpl=tpl.replace('@mass@',format(size['Moon']['g'],'.2f'))
    pack=sum(hardware[key] for key in ('pack','cellular','ble','sat'))
    for key,default in [('battery',pack),('fees',hardware['fixed']),('module',hardware['chip'])]:
        tpl=tpl.replace('@'+key+'@',str(default))
    return tpl.replace('/*@embed*/null',data)
if __name__=='__main__':
    path=d.parent/'Start.html'
    out=render()
    if '--check' in sys.argv:assert path.read_text()==out
    else:path.write_text(out)
    print('PASS offline start page from Budget.xlsx, Home.csv, Usable-search.csv and size.json')
