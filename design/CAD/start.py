"""以实际 STEP 的回读网格和 CAM 铜面图生成无网络依赖的交互查看器。"""
from pathlib import Path
import json,base64,csv
D=Path(__file__).resolve().parent
root=D.parents[1]
template=(D/'start.tpl').read_text()
board={}
images=[]
for name in ['Core','Power']:
 folder=root/'hardware'/name
 with (folder/'CPL.csv').open(encoding='utf-8-sig') as fh:
  for row in csv.DictReader(fh):board[row['Designator']]=name
 for face in ['top','bottom']:
  images.append('data:image/png;base64,'+base64.b64encode((folder/f'PCB-{face}.png').read_bytes()).decode())
assert len(board)==53
mesh=json.loads((root/'case/mesh.json').read_text())
assert set(board)<=mesh['parts'].keys() and len(mesh['parts'])==116
for k,o in [('MESH',mesh),('ASSIGN',board),('TEXTURES',images)]:
 placeholder='@'+k+'@'
 assert template.count(placeholder)==1
 template=template.replace(placeholder,json.dumps(o,ensure_ascii=False,separators=(',',':')))
(root/'Start.html').write_text(template)
print('Start.html',len(template.encode()),'bytes')
