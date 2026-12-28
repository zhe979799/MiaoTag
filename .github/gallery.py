"""Build the Pages artifact from four sibling checkouts a5 through a8."""
from pathlib import Path
import re
import shutil

out = Path("site")
out.mkdir()
assets = {
    "a5": "Inside Wear Compare Studio",
    "a6": "Exploded Mini-Exploded Internal Mini-Internal Mini-Pair Mini-Wear Mini-OnCat Mini-Profile Wired",
    "a8": "Boards Exploded Hero Inside Charging Belt Wear Profile Pair",
    "a7": "Boards Exploded Hero Inside Charging Belt Wear Profile Pair",
}
titles = {"a5":"Moon 全弧形", "a6":"Moon C 与 Mini", "a7":"双板叠放", "a8":"轻量叠板 · 活动记录"}
covers = ["Studio", "Mini-Pair", "Hero", "Hero"]
style = """<style>
#versions{display:flex;align-items:center;gap:4px;max-width:1180px;margin:auto;padding:14px 0;flex-wrap:wrap;font:600 15px system-ui}
#versions a{color:#185c51;text-decoration:none;border:0;padding:8px 14px;border-radius:24px}
#versions a:first-child{margin-right:auto;letter-spacing:-.5px;font-size:19px}
#versions a:hover{background:#daebe4}
#versions a[aria-current]{background:#185c51;color:white}
@media(max-width:560px){#versions a{padding:7px 8px}}
</style>"""
cards = ""
for (name, images), cover in sorted(zip(assets.items(), covers), reverse=True):
    src = Path(name)
    dest = out/name
    (dest/"visuals").mkdir(parents=True)
    for item in images.split():
        file = src/"visuals"/(item+".png")
        assert file.is_file() and not file.is_symlink()
        shutil.copyfile(file, dest/"visuals"/file.name)
    nav = style+'<div id="versions"><a href="../index.html">喵迹 · MiaoTag</a>'
    for other in assets:
        current = ' aria-current="page"' if name==other else ''
        nav += f'<a href="../{other}/index.html"{current}>{other.upper()}</a>'
    nav += '</div>'
    page = src/("case/Preview.html" if name=="a5" else "Start.html")
    s = re.sub(r'<header>.*?</header>',nav,page.read_text(),count=1,flags=re.S)
    if name=="a5":
        s = s.replace('../visuals/', 'visuals/').replace('<a id="cad">装配 STEP ↗</a>', '')
        s = s.replace("el('cad').href='Moon-fit.step';", "")
        s = re.sub(r'<div class="actions"><a href="Dock-fit.step">.*?</div>', '', s)
    if name=="a6":
        s = s[:s.index('<details class="details">')]+'<p class="foot">工程样机设计，续航及佩戴安全待实物验证。</p></main>\n'+s[s.index('<script>'):]
        s = s[:s.index('function calculate(){')]+s[s.index('function sections(mesh){'):]
        s = s.replace("$('cutLink').hidden=false;", "")
        s = re.sub(r'<a [^>]*href="(?:case|design)/[^"]+">.*?</a>', '', s)
    if name in ("a7","a8"):
        s = s[:s.index('<div class="section" id="files">')]+s[s.index('<p class="end small">'):]
        s = s.replace('<a href="design/Scale.pdf">改看装配图与纸样</a>', '请使用支持解压的现代浏览器')
    assert not re.search(r'\.(?:step|stl|pdf|xlsx|csv|eprj3|lua)\b',s,re.I)
    for url in re.findall(r'(?:href|src)="([^"]+)"',s):
        assert url.startswith(('#','../index.html','../a5/','../a6/','../a7/','../a8/')) or (url.startswith('visuals/') and (dest/url).is_file()),url
    (dest/"index.html").write_text(s)
    cards += f'<a href="{name}/index.html"><img src="{name}/visuals/{cover}.png" alt=""><div>{name.upper()} <span>↗</span><h2>{titles[name]}</h2></div></a>'
(out/"index.html").write_text("""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>喵迹 MiaoTag · 三维展厅</title>
<style>
body{background:#f5f6f2;color:#163e39;margin:0 auto;width:90%;max-width:1170px;font:16px system-ui}
header{padding:5vh 0;border-bottom:1px solid #d8e0da;font-weight:700;font-size:21px}
h1{font-size:clamp(31px,5vw,58px);margin:7vh 0 10px;letter-spacing:-.04em}
p,footer{color:#596d69;margin:0 0 5vh;line-height:1.7}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,238px),1fr));gap:20px;margin-bottom:4vh}
a{background:white;border:1px solid #dee6e2;overflow:hidden;border-radius:22px;color:#187464;text-decoration:none;font-weight:650}
a:hover{border-color:#187464}img{display:block;width:100%;aspect-ratio:1.43;object-fit:cover}
div{padding:22px}span{float:right;font-size:23px}h2{color:#163e39;margin:5px 0 0;font-size:23px}footer{font-size:14px}
</style><header>喵迹 · MiaoTag</header><h1>猫用定位器三维展厅</h1><p>选择版本，拖动查看机身、内部结构与佩戴效果。</p>
<main>"""+cards+"""</main><footer>工程样机设计 · 佩戴图为比例模拟，尺寸与安全性待实物验证。</footer></html>""")
