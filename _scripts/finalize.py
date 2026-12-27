#!/usr/bin/env python3
import os, html
ROOT=os.path.expanduser("~/workspace/proactivity/yujin-maps-new3/工程包")
rows=[]; tot_e=tot_i=tot_f=0
for mode in ("战场争夺","搜打撤"):
    for name in sorted(os.listdir(os.path.join(ROOT,mode))):
        d=os.path.join(ROOT,mode,name)
        if not os.path.isdir(d): continue
        elems=len(os.listdir(os.path.join(d,"元素层"))) if os.path.isdir(os.path.join(d,"元素层")) else 0
        imgs=sum(1 for r,_,fs in os.walk(d) for x in fs if x.lower().endswith((".jpg",".png",".webp")))
        files=sum(len(fs) for _,_,fs in os.walk(d))
        size=sum(os.path.getsize(os.path.join(r,x)) for r,_,fs in os.walk(d) for x in fs)
        # 硬链接去重实际占用
        seen=set(); real=0
        for r,_,fs in os.walk(d):
            for x in fs:
                p=os.path.join(r,x); st=os.stat(p)
                if st.st_ino in seen: continue
                seen.add(st.st_ino); real+=st.st_size
        rows.append((mode,name,elems,imgs,files,real))
        tot_e+=elems; tot_i+=imgs; tot_f+=files
        print(mode,name,elems,imgs,files,round(real/1e9,2),"GB")
with open(os.path.join(ROOT,"README-工程包总索引.md"),"w") as f:
    f.write("# 《余烬》六张战场地图工程包总索引(2026-12-27)\n\n")
    f.write("两模式分开各三张。标准对齐旧三张爆破地图工程包: 每元素单独文件夹, 主图21 + 子件5x11 + 材质PBR四通道(硬链接材质池) + 构建卡/参数卡/来源清单; 含元素清单、点位表、总施工说明、查看版。\n")
    f.write("来源如实标注: 效果/白膜为程序工程示意渲染2048x1152, 拓扑/UV示意非真实网格导出, PBR程序派生2048非烘焙; 正式建模照构建卡数值在DCC完成。未上传GitHub。\n\n")
    f.write("| 模式 | 地图 | 元素 | 图文件 | 总文件 | 实际占用 |\n|---|---|---|---|---|---|\n")
    for mode,name,e,i,fl,real in rows:
        f.write(f"| {mode} | [{name}]({mode}/{name}/查看版.html) | {e} | {i} | {fl} | {real/1e9:.2f}GB |\n")
    f.write(f"| 合计 | 6图 | {tot_e} | {tot_i} | {tot_f} | |\n")
cards="".join(f'<figure><a href="{mode}/{name}/查看版.html"><img loading="lazy" src="{mode}/{name}/元素层/E001-{os.listdir(os.path.join(ROOT,mode,name,"元素层"))[0].split("-",1)[1] if False else ""}"></a></figure>' for mode,name,_,_,_,_ in [])
# 总查看版: 每图取E001主图
items=[]
for mode,name,e,i,fl,real in rows:
    el=sorted(os.listdir(os.path.join(ROOT,mode,name,"元素层")))[0]
    src=f"{mode}/{name}/元素层/{el}/主图/01-效果单体.jpg"
    items.append(f'<figure><a href="{mode}/{name}/查看版.html"><img loading="lazy" src="{html.escape(src)}"></a>'
                 f'<figcaption>{mode} · {name}<br>{e}元素 · {i}图 · 点开看全图查看版</figcaption></figure>')
with open(os.path.join(ROOT,"查看版-六图工程包总览.html"),"w") as f:
    f.write(f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>六张战场地图工程包总览</title>
<style>body{{background:#14181e;color:#e8ecf0;font-family:sans-serif;margin:24px}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:18px}}
figure{{margin:0;background:#1d232c;padding:12px;border-radius:10px}}img{{width:100%;border-radius:6px}}figcaption{{margin-top:8px;color:#c8d2de}}</style></head><body>
<h1>《余烬》六张战场地图工程包</h1><p>战场争夺3 + 搜打撤3, 共{tot_e}元素 / {tot_i}图。程序工程示意渲染, 拓扑/UV示意非真实网格, PBR程序派生非烘焙。</p>
<div class="grid">{''.join(items)}</div></body></html>""")
print("TOTAL",tot_e,tot_i,tot_f)
