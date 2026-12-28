"""在全新文件夹内重建 CAD，不覆盖工程包中的原始交付物。"""
from pathlib import Path
import subprocess,sys,os
D=Path(__file__).resolve().parent
if len(sys.argv)>2:raise SystemExit('用法   python rebuild.py [全新输出目录]')
dest=Path(sys.argv[1]).resolve() if len(sys.argv)==2 else D/'build'
dest.mkdir(parents=True,exist_ok=False)
env=dict(os.environ,MIAOTAG_BUILD=str(dest),OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
def run(file,*args):
    subprocess.run([sys.executable,'-B','-u',str(D/file),*args],env=env,cwd=D,check=True)
for tag in ('MoonC','Mini','Pebble'):run('generate.py',tag)
run('mesh.py')
# 全部尺寸文字、图片与电子资料来自原始包。相对链接保持指向同一套工程资料。
run('page.py')
from urllib.parse import quote
import re
preview=dest/'Start.html'
def resolve(m):
    key,link=m[1],m[2]
    if not link or link.startswith(('#','data:','http:','https:')):return m[0]
    if (dest/link).exists():return m[0]
    source=D.parents[1]/link
    if source.is_file():
        path=quote(os.path.relpath(source,dest).replace(os.sep,'/'))
        return key+'="'+path+'"'
    return m[0]
# WebGL 画廊通过 JavaScript 切图，复制相应渲染结果保留离线预览。
import shutil
shutil.copytree(D.parents[1]/'visuals',dest/'visuals')
preview.write_text(re.sub(r'(href|src)="([^"]+)"',resolve,preview.read_text(encoding='utf-8')),encoding='utf-8')
run('footprint.py')
for file in ('stack.py','checkmini.py','verifygap.py','bound.py','stand.py','align.py'):run(file)
for tag in ('MoonC','Mini'):run('slide.py',tag)
print('CAD 和检查报告输出到',dest)
