"""Build five standalone, editable SVG pages, render in Chrome, and write the gallery."""
from pathlib import Path
from html import escape
import subprocess as sp, tempfile,struct, math
ROOT=Path(__file__).resolve().parent
chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
names=['01_mot_architecture_overview','02_multimodal_encoding_tokenization','03_rolling_kv_cache_and_attention_mask','04_knowledge_insulation_and_async_execution']
titles=['π₁ 三专家不对称 MoT 架构与全链路数据流（vs. 原版对称 MoT）','π₁ 多模态编码、Tokenizer 转换与向量序列排布','1 Hz 滚动 KV 缓存驱逐机制与 6×6 区块注意力掩码矩阵','知识隔离（Knowledge Insulation）梯度流与多频率异步执行时间轴']
captions=['理解主干生成推理文本。生成和价值专家各自读取主干的键值缓存，部署时只需生成连续动作。','沿五条路径比较离散符号、视觉向量与连续控制信号。底部展示主干与生成专家之间如何共享上下文。','观察相隔一秒的两个窗口，再按行读取矩阵。动作预测无需访问未来视频，因此推理时可以省去视频去噪。','训练时沿反向箭头看哪些参数会更新。部署时沿时间轴看任务推理、运动推理、视觉记忆和控制如何并行。']
sources=['π₁ 论文图 3、§3.1–3.5  ·  官网架构图  /  Meta MoT，arXiv:2411.04996','π₁ 论文图 3、§3.1–3.3  ·  官网架构图  /  +4 s 为官网示例时点','π₁ 论文 §3.2–3.5、图 4  /  区块矩阵按公开依赖关系绘制','π₁ 论文 §3.3–3.5、图 4、图 15  ·  官网任务时域评测']
names.append('05_tensor_shape_dataflow')
titles.append('π₁ 全流程关键变量与张量维度（Tensor Shape / Size）变化图')
captions.append('沿四个阶段追踪五条数据流。部署时，生成专家的查询长度从 T + S_vid 缩短到 T。视觉缓存每秒只替换一帧，文本长度仍会影响总显存。')
sources.append('π₁ 论文 §3.1–3.4  /  Qwen3-8B config.json  ·  假设沿用基座层数、头维与词表。H_q′ 为生成专家查询头数，+4 s 为官网示例。')
F='"PingFang SC","Hiragino Sans GB","STHeiti",-apple-system,sans-serif'
N='#14253E';S='#52657D';L='#D8E2ED';W='#FFFFFF';B='#F6F9FC'
V='#5046B9';I='#304DA9';G='#007969';A='#AC5908';R='#C62E58';D='#16824F'
pal={V:('#F0EFFF','#D9D5FA'),I:('#EAF0FF','#C9D7F9'),G:('#E4F7F3','#B6E6DE'),A:('#FFF4DF','#F6DAA7'),R:('#FFECF1','#F7C1D0'),D:('#E8F8EE','#B8E7CB'),S:(B,L)}
out=[]
def put(s):out.append(s)
def rect(x,y,w,h,fill=W,stroke='none',r=10,sw=1.3,attr=''):
    put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {attr}/>')
def card(x,y,w,h,c=S):
    rect(x,y,w,h,W,pal[c][1],18,1.5,'filter="url(#shade)"')
def box(x,y,w,h,c,r=10):
    rect(x,y,w,h,*pal[c],r)
def t(x,y,s,size=18,c=N,b=500,anchor='start',mono=False,mw=None):
    attr=' class="mono"' if mono else ''
    if mw:attr+=f' data-max="{mw}"'
    markup=escape(s).replace('ℝᵀˣᵈ','ℝ<tspan dy="-7" font-size="13">T×d</tspan>')
    put(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{b}" font-size="{size}" fill="{c}"{attr}>{markup}</text>')
def mid(x,y,s,*a,**k):t(x,y,s,*a,anchor='middle',**k)
def path(d,c=S,w=2,arr=False,dash=False):
    extra=f' marker-end="url(#a{c[1:]})"' if arr else ''
    if dash:extra+=' stroke-dasharray="7 6"'
    put(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')
def line(x,y,X,Y,c=L,w=1.4,arr=False,dash=False):path(f'M{x} {y}L{X} {Y}',c,w,arr,dash)
def arrow(x,y,X,Y,c=I,w=2.6):line(x,y,X,Y,c,w,True)
def dot(x,y,r,c):put(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def tag(x,y,w,s,c,solid=False,h=30,size=16):
    rect(x,y,w,h,c if solid else pal[c][0],'none',h/2)
    mid(x+w/2,y+h/2+size*.34,s,size,W if solid else c,600,mw=w-10)
def group(x,y,scale=1):put(f'<g transform="translate({x} {y}) scale({scale})">')
def end():put('</g>')
def icon(x,y,k,c,scale=1):
    group(x,y,scale)
    shapes={
    'camera':'M2 8H22V26H2ZM22 14L31 9V25L22 20M7 13H12',
    'plan':'M8 3H3V30H26V3H21M10 1H19V7H10ZM8 14L10 16L14 12M17 15H21M8 23L10 25L14 21M17 24H21',
    'goal':'M16 3A13 13 0 1 0 29 16M16 9A7 7 0 1 0 23 16M16 16L29 3M23 4V9H29',
    'meta':'M2 8H8M15 8H30M2 23H18M25 23H30M8 5H14V11H8ZM18 20H24V26H18Z',
    'value':'M2 29H30M6 24V19M14 24V14M22 24V9M3 13L14 4H26M22 1L26 4L22 8',
    'cut':'M12 10A5 5 0 1 0 2 10A5 5 0 1 0 12 10M12 23A5 5 0 1 0 2 23A5 5 0 1 0 12 23M11 13L29 26M11 20L29 6',
    'wave':'M1 17Q6 2 11 16T21 16T31 16M2 27H30',
    'video':'M2 9H26V29H2ZM7 4H31V24M11 15L18 19L11 23Z',
    'token':'M2 7H30V25H2ZM11 7V25M20 7V25',
    'cache':'M2 7Q16 -1 30 7V25Q16 33 2 25ZM2 7Q16 15 30 7M2 16Q16 24 30 16',
    'text':'M3 4H29V10M16 5V28M10 28H22M3 10V4',
    'layers':'M1 9L16 2L31 9L16 16ZM1 16L16 23L31 16M1 23L16 30L31 23'}
    path(shapes[k],c,2.3);end()
def wave(x,y,w,h,c=G):
    for i,col in enumerate([c,'#4BC6AE',I]):
        path('M'+' L'.join(f'{x+w*j/42:.1f} {y+h*(.5+.31*math.sin(j/8+i*1.75)+.12*math.sin(j/3+i)):.1f}' for j in range(43)),col,2.2)
def start(i):
    out.clear()
    put(f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titles[i]}</title>
<style>body{{margin:0;overflow:hidden;background:{B};font-family:{F}}}svg{{display:block;width:100vw;height:100vh}}.mono{{font-family:"SF Mono",Menlo,monospace}}</style>
<body><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 960" role="img" aria-label="{titles[i]}"><desc>{captions[i]}</desc><defs>
<filter id="shade" x="-10%" y="-15%" width="120%" height="140%" color-interpolation-filters="sRGB"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#213A60" flood-opacity=".055"/></filter>''')
    for c in [S,V,I,D,G,R,A,N,W]:
        put(f'<marker id="a{c[1:]}" viewBox="0 0 11 10" refX="10" refY="5" orient="auto" markerWidth="11" markerHeight="10" markerUnits="userSpaceOnUse"><path d="M0 0L11 5L0 10Z" fill="{c}"/></marker>')
    put('</defs>');rect(0,0,1600,960,B,r=0)
    for j,c in enumerate([V,I,G]):path(f'M{46+j*10} 42l7 -16',c,5)
    t(94,40,'PHYSICAL INTELLIGENCE    /    π₁    ·    模型原理图解',16,I,650)
    for j in range(len(names)):rect(1468-(len(names)-j)*35,30,29,6,I if i==j else '#D1DBEA',r=3)
    t(1556,40,f'{i+1:02d} / {len(names):02d}',18,I,600,'end',True)
    t(44,94,titles[i],36,N,680,mw=1510)
    line(44,918,1556,918)
    t(44,945,sources[i],15,S)
    t(1556,945,['架构与数据流','编码与表征','缓存与注意力','训练与部署','张量维度与显存'][i],15,I,600,'end')
def save(i):
    if i==4:
        data=enrich_diagram()
        put('</svg>'+EXPLORER.replace('__DATA__',data)+'</body></html>')
    else:
        put('</svg></body></html>')
    (ROOT/(names[i]+'.html')).write_text('\n'.join(out),encoding='utf8')
def section(x,y,n,s,c=N):
    rect(x,y-22,32,29,c,r=7);mid(x+16,y-1,n,17,W,650)
    t(x+45,y,s,23,c,650)
# 01 • functional architecture
start(0)
card(44,125,320,535)
t(68,169,'多模态输入',24,N,650)
for j,(kind,name,desc,c) in enumerate([
 ('camera','VIDEO','多视角图像 · 当前及历史帧',I),('plan','RUNNING CONTEXT','<plan> 计划 / <memory> 记忆',V),('goal','GOAL','自然语言任务指令',V),('meta','METADATA','quality 5/5  ·  speed 4/5',V),('value','ADVANTAGE','优势标签 · 如 p90',A)]):
    y=194+j*91
    line(68,y,340,y)
    icon(65,y+28,kind,c,.89)
    t(108,y+36,name,16,c,650,mono=True)
    t(108,y+64,desc,16 if j in [1,3] else 17,N,500,mw=245)
arrow(365,320,407,320,V)
card(411,125,488,362,V)
rect(411,125,488,102,V,r=17);rect(411,182,488,45,V,r=0)
t(435,166,'理解主干',26,W,650);t(561,165,'Understanding Backbone',20,W,600)
t(435,202,'8B VLM  ·  Qwen3-8B 纯语言初始化',19,W,550)
icon(437,246,'layers',V,.86);t(481,268,'定制 ViT 从零训练，编码多视角图像',19,V,600)
line(435,291,875,291)
for j,(key,s) in enumerate([('Task Reasoning','规划子任务，更新计划与记忆'),('Motion Reasoning','<think> 降低右夹爪…'),('离散动作 Token','−17, 142   ·   训练监督')]):
    y=335+j*57
    t(435,y,key,18,N,620,mw=184);t(628,y,s,17,S,mw=250)
arrow(655,488,655,529,I);t(672,516,'写入',16,I,600)
box(411,532,488,128,I,16)
icon(436,553,'cache',I,.94);t(482,577,'共享 KV Cache',23,I,650)
t(435,620,'全局前缀  +  1 Hz 滚动视觉窗口  +  推理上下文',18,I)
path('M900 595H955V470M955 388V291H1009',I,3,True);arrow(955,595,1009,595,I,3);dot(955,595,5,I)
for y in [291,595]:
    dot(979,y,16,W);icon(967,y-12,'cut',R,.74)
mid(955,422,'单向读取',17,I,650);mid(955,448,'主干 KV',17,I,650)
card(1013,125,543,335,G)
t(1037,165,'生成专家',25,G,650);t(1158,164,'Generation Expert',20,G,600)
t(1037,201,'Flow Matching  ·  从零训练',18,S)
tag(1392,176,140,'NOISE  +  t',G,True)
for j,(a,b,v) in enumerate([("连续动作块  a′ ∈ ℝᵀˣᵈ","关节角 / 夹爪 / 底盘速度","推理保留"),("未来视频隐变量  ·  +4 s","冻结视频 VAE · 仅训练期监督","推理跳过")]):
    y=222+111*j
    box(1036,y,496,97,G if j==0 else S,12)
    if j==0:wave(1052,y+22,68,52)
    else:icon(1065,y+28,'video',G,1.25)
    t(1139,y+39,a,20,G,630);t(1139,y+72,b,17,S)
    tag(1423,y+18,94,v,G if j==0 else S,j==0,size=16)
card(1013,482,543,178,A)
t(1037,524,'价值专家',25,A,650);t(1158,523,'Value Expert',20,A,600)
tag(1426,501,106,'仅训练期',A)
t(1037,568,'价值分布 V（状态）与动作价值 Q（状态、动作）',19,N,550)
t(1037,610,'在线计算 Advantage，供 RECAP 优势条件训练',18,A,600)
path('M1180 661V702H849M390 702H205V665',A,2.3,True,True)
rect(388,684,463,34,B);mid(620,708,'训练反馈    ·    优势标签作为策略条件回到输入端',18,A,600)
icon(1239,688,'cut',R,.85);t(1277,708,'Stop-Gradient  /  知识隔离',18,R,620)
card(44,745,1512,151)
for x,s in [(68,'MoT 结构对照'),(415,'参数拆分'),(762,'注意力与信息流'),(1199,'梯度路径')]:t(x,779,s,17,S,600)
line(68,793,1530,793)
for j,row in enumerate([('原版 MoT  ·  Meta','按模态对称拆分','全序列自注意力，按任务设掩码','可跨模态回传'),('π₁ MoT  ·  Physical Intelligence','按功能拆分为一主干、两专家','单向读取主干 KV，专家内非对称掩码','知识隔离，专家梯度止于 KV')]):
    for x,s in zip([68,415,762,1199],row):t(x,830+43*j,s,18,V if j else N,600 if j else 500)
save(0)
# 02 • encoding routes
start(1)
for x,s in [(68,'原始输入与监督信号'),(459,'编码器 / Tokenizer'),(869,'向量序列'),(1300,'目标模块')]:t(x,146,s,20,S,620)
rows=[
('camera','多视角图像流  ·  VIDEO','当前帧 + 前 5 帧，1 Hz','定制 ViT-g/16  ·  从零训练','Patch 切分 → 线性投影 → ViT','视觉 Patch 嵌入','连续向量 · 按视角与时间组织','8B 理解主干','视觉上下文'),
('text','指令 / 上下文 / 条件标签','GOAL、<plan> / <memory> 等','Qwen3 Text Tokenizer（示意）','文本切分 → 离散 Token ID','词嵌入向量','离散 ID → Embedding','8B 理解主干','语言与条件'),
('token','离散动作监督  ·  VLM 侧','机器人动作序列','动作离散化 → 词表映射','动作 Token 示例   −17, 142','动作词嵌入','离散目标 · 自回归监督','8B 理解主干','学习动作表征'),
('wave','连续动作块  a′ ∈ ℝᵀˣᵈ','高斯噪声 ε  +  Flow 时间步 t','加噪与连续投影','时间条件通过 RMSNorm 注入','加噪动作嵌入','连续向量 · 动作空间','Generation Expert','连续动作生成'),
('video','未来多视角视频帧','观测之后的视频，示例至 +4 s','冻结 Video VAE 编码','隐空间加噪，独立噪声调度','未来视频隐变量','连续向量 · 视频潜空间','Generation Expert','视频监督 · 仅训练期')]
for j,(k,a,b,d,e,f,g,h,m) in enumerate(rows):
    y=167+102*j;c=V if j<3 else G
    rect(44,y,1512,91,W,L,13)
    rect(62,y+21,49,49,pal[c][0],r=12);icon(72,y+31,k,c,.91)
    for x,top,bot,lim in [(128,a,b,285),(459,d,e,333),(982,f,g,246)]:
        t(x,y+39,top,20,N,620,mw=lim);t(x,y+69,bot,16 if j==1 and x==128 else 17,S,mw=lim)
    for x in (412,816,1237):arrow(x,y+46,x+26,y+46,c,2.3)
    rect(1289,y+9,256,73,pal[c][0],r=10)
    mid(1417,y+39,h,20,c,650);mid(1417,y+66,m,17,c)
    if j in (0,4):
        for u in range(3):
            for v in range(6):
                rect(867+v*15,y+24+u*15,12,12,[c,pal[c][1],'#9892E8' if not j else '#68BFAD'][(u*2+v*v+v//2+j)%3],r=2)
    elif j==3:wave(865,y+18,87,56)
    else:
        for u in range(7):
            for v in range(4):
                rect(868+u*13,y+23+v*12,9,10,[V,'#AEA8F3','#D8D6FF','#7269D5'][(u*3+v+u*v+j)%4],r=2)
card(44,696,1512,203)
t(68,736,'统一序列排布',23,N,650)
t(254,735,'按功能分组，长度不代表 Token 数量。前缀含 GOAL、计划与记忆，以及下列可选条件。',16,S)
t(68,778,'VLM  主干序列',18,V,650);t(1036,778,'生成专家序列',18,G,650)
for x,w,a,b,c in [(68,250,'全局前缀 · 离散 Token','quality / speed / ADVANTAGE',V),(328,248,'1 Hz 视觉 Patch 向量','6 个多视角观测时点',I),(586,254,'推理文本与离散动作','动作 Token 仅训练监督',V),(1036,232,'连续动作块向量','推理时保留',G),(1278,253,'未来视频隐变量向量','仅用于训练',G)]:
    box(x,795,w,81,c)
    mid(x+w/2,829,a,18,c,600);mid(x+w/2,856,b,16,S)
mid(938,814,'单向读取 KV',17,I,650);arrow(862,835,1013,835,I)
mid(938,863,'Stop-Gradient',16,R,600)
save(1)
# 03 • cache and conditional attention
start(2)
card(44,125,706,773);card(770,125,786,773)
section(68,171,'A','滚动 KV Cache  ·  相邻两次观测',I)
box(68,201,658,117,D,13)
icon(88,220,'cache',D,.9);t(130,243,'全局前缀 KV',22,D,650);tag(536,218,166,'整个回合可见',D,True)
t(91,287,'GOAL    /    METADATA    /    ADVANTAGE',20,D,600,mono=True)
t(69,363,'视觉记忆窗口',21,I,650);t(725,363,'1 Hz   ·   当前帧 + 过去 5 帧',18,S,550,'end')
for j,y in enumerate([400,563]):
    mid(114,y+42,['t','t + 1 s'][j],19,N,650,mono=True)
    for u in range(6):
        x=171+94*u;offset=u-5+j
        c=R if offset==-5 else G if offset==1 else I
        rect(x,y,82,72,pal[c][0] if offset!=0 else I,c if c!=I else pal[I][1],10,2 if c!=I else 1.2,'stroke-dasharray="6 4"' if c==R else '')
        mid(x+41,y+31,'t' if not offset else f't{offset:+d} s'.replace('-','−'),17,W if not offset else c,600,mono=True)
        for a in range(5):rect(x+16+11*a,y+45,7,11,W if not offset else c,r=1.7)
for u in range(5):
    x=306+94*u;arrow(x,481,x-94,554,I,2.2)
path('M164 458H111V490',R,2.2,True,True)
mid(111,515,'EVICT',17,R,700,mono=True);mid(111,539,'驱逐释放',16,R,600)
mid(696,527,'写入新帧',15,G,650);arrow(696,534,696,557,G)
box(68,667,658,78,I,12)
t(90,699,'固定 6 个槽位，单步视觉计算与 KV 显存开销恒定',20,I,650)
t(90,727,'在视角数、分辨率与每帧 Token 数固定时，开销不随回合增长。',16,S)
t(68,791,'短期视觉记忆',19,I,620);t(230,791,'滚动 KV 覆盖最近 5 秒的多视角变化。',18,N)
line(68,812,725,812)
t(68,846,'长期文本记忆',19,D,620);t(230,846,'<plan> / <memory> 随任务更新，',18,N)
t(230,875,'可跨数十分钟保留进度与物体状态。',18,N)
section(796,171,'B','6 × 6 区块注意力掩码',I)
t(796,209,'按行读取，每一格表示该 Query 能否访问对应列的 Key / Value。',17,S)
matrix=[['前缀','×','×','×','×','×'],['可见','滑窗','×','×','×','×'],['可见','可见','因果','×','×','×'],['读 KV']*3+['双向','×','×'],['读 KV']*3+['可见','双向','×'],['读 KV']*3+['×','×','自身']]
labels=['VLM 全局前缀','VLM 1 Hz 视觉窗口','VLM 推理与离散动作','生成 · 连续动作','生成 · 未来视频 +4 s','价值 · V / Q']
cols=[V,I,V,G,G,A];nums='①②③④⑤⑥'
t(796,260,'Query  ↓',18,S,600);t(905,260,'Key / Value  →',16,S,550)
for j in range(6):
    x=1043+81*j;mid(x+37,262,nums[j],24,cols[j],600)
    y=279+62*j
    t(795,y+35,nums[j],23,cols[j],600);t(827,y+34,labels[j],18,cols[j],600,mw=207)
    for u,val in enumerate(matrix[j]):
        x=1043+81*u
        c=R if val=='×' else I if val=='读 KV' else cols[j]
        high=(j,u)==(3,4)
        fill=R if high else '#FFF1F5' if val=='×' else '#DFE7FF' if val=='读 KV' else pal[c][0]
        rect(x,y,74,55,fill, G if (j,u)==(4,3) else 'none',8,2)
        mid(x+37,y+(37 if val=='×' else 34),val,27 if val=='×' else 17,W if high else c,650)
icon(796,669,'cut',R,.78);t(831,689,'读 KV ＝ 单向访问主干，反向停止梯度',17,I,600)
t(1219,689,'×  屏蔽',17,R,650);t(1320,689,'双向 ＝ 块内互见',17,G,600)
box(795,713,735,99,R,12)
t(817,752,'④ 不看 ⑤，推理时可跳过整个视频去噪过程',22,R,650)
t(817,786,'⑤ 可看 ④。训练时，未来视频预测利用动作信息学习场景变化。',18,N)
t(796,849,'论文明确给出动作与未来视频的单向依赖，其余格子按功能归纳。',16,S)
t(796,875,'读取第 ③ 列时只取已有的上下文，不含未来标签。逐 Token 细节为示意。',16,S)
save(2)
# 04 • training and asynchronous serving
start(3)
card(44,124,1512,357)
section(68,165,'A','训练期  ·  前向共享信息，反向隔离梯度',N)
for x,c,a in [(820,I,'前向读取'),(1005,D,'主干梯度'),(1188,R,'专家梯度')]:
    line(x,157,x+46,157,c,3.2,True,c==R);t(x+58,163,a,17,c,600)
icon(1379,143,'cut',R,.82);t(1417,163,'梯度截断',17,R,600)
box(68,205,310,87,V)
mid(223,241,'8B VLM + 定制 ViT',22,V,650)
mid(223,270,'理解主干',17,V,600)
box(68,344,310,88,D)
mid(223,379,'多模态图文 + 推理文本 Loss',18,D,620)
mid(223,408,'+ 离散动作 Token Loss',18,D,620)
arrow(223,342,223,296,D,4);t(241,325,'更新主干',16,D,650)
arrow(380,250,453,250,I,3)
box(457,205,237,227,I)
icon(552,229,'cache',I,1.42)
mid(575,313,'Shared KV Cache',21,I,650)
mid(575,350,'共享键值缓存',18,I,600)
mid(575,393,'专家只读取主干状态',16,S)
for j,(c,name,label,loss,target) in enumerate([(G,'Generation Expert','生成专家','Flow Matching Loss','连续动作 + 未来视频'),(A,'Value Expert','价值专家','RECAP  ·  V / Q Loss','状态价值与动作价值')]):
    y=205+j*126
    box(842,y,268,101,c)
    mid(976,y+41,name,21,c,650);mid(976,y+74,label,18,c,600)
    box(1248,y,282,101,c)
    mid(1389,y+41,loss,20,c,650);mid(1389,y+74,target,17,N)
    arrow(695,y+28,838,y+28,I,3)
    line(840,y+74,720,y+74,R,3.8,True,True)
    line(710,y+56,710,y+90,R,4)
    icon(736,y+37,'cut',R,.82)
    mid(775,y+96,'Stop-Grad',14,R,650)
    arrow(1112,y+28,1244,y+28,c,2.5)
    line(1246,y+74,1114,y+74,R,3.8,True,True)
    mid(1179,y+61,'仅更新专家',16,R,600)
t(68,463,'隔离连续控制梯度，保护主干的语义推理能力。',17,N,600)
t(680,463,'π₁ 公开基准均分',17,S,600)
t(853,463,'任务规划 77.6%   /   空间理解 83.6%',18,V,650)
t(1198,463,'各含 5 项基准，数据为整模结果',16,S)
card(44,501,1512,396)
section(68,542,'B','推理期  ·  多频率异步执行',N)
t(558,541,'任务与运动推理按需调整推理量，动作分支持续读取最新可用 KV。',17,S)
tag(1293,518,236,'跳过视频与价值专家',G)
X=492;step=112
for i in range(10):
    x=X+i*step
    line(x,649,x,822,'#D6DFEC',1.3,False,True)
    if i-4 in (-4,-2,0,1,3,5):mid(x,583,('0' if i==4 else f'{i-4:+d}'.replace('-','−'))+' s',17,I if i==4 else S,650,mono=True)
line(X,593,1500,593,L)
for j,(label,note,c) in enumerate([
('任务推理  ·  Task Reasoning（低频突发）','每 1–2 s  /  按需更新 <plan> 与 <memory>',V),
('运动推理  ·  Motion Reasoning','约每 250 ms  /  <think> 生成运动指令',V),
('滚动视觉 KV  ·  Rolling Visual KV Cache','固定 1 Hz  /  追加新帧，驱逐最旧帧',I),
('动作生成  ·  Generation Expert','高频流式  /  连续动作块 a′ ∈ ℝᵀˣᵈ',G)]):
    y=623+j*59
    t(68,y-5,label,18,c,650,mw=401);t(68,y+22,note,16,S,mw=405)
    if j:line(68,y-28,460,y-28)
    if j==0:
        for i,s in [(0,'检查进度'),(2,'子任务切换'),(4,'更新计划'),(5.5,'异常恢复'),(7.5,'更新记忆')]:
            x=X+step*i
            rect(x,y-16,125 if i in (2,5.5) else 105,34,V if i in (2,5.5) else pal[V][0],r=7)
            mid(x+(62.5 if i in (2,5.5) else 52.5),y+7,s,16,W if i in (2,5.5) else V,600)
    if j==1:
        for u in range(36):
            h=30 if u%8 in (0,1,2) else 21
            rect(X+28*u,y-h/2,19,h,V if h==30 else '#9991E0',r=4)
    if j==2:
        line(X,y,1500,y,I,2.4)
        for u in range(10):
            x=X+step*u
            rect(x-13,y-13,26,26,I,r=6)
            line(x-6,y,x+6,y,W,2);line(x,y-6,x,y+6,W,2)
    if j==3:
        for u in range(54):
            rect(round(X+step*u/6,2),y-15,16,30,[G,'#149C88','#49BDA8'][u%3],r=3)
line(68,835,1531,835)
t(68,872,'官网实测',18,N,650)
t(174,873,'5×',25,G,700)
t(230,872,'GPT-6.2 Astra 与 Fable 5.2 的单回合耗时约为 π₁ 的 5 倍。',18,N)
t(1530,872,'动作块驱动机械臂、夹爪与底盘，图中密度仅为示意。',16,S,500,'end')
save(3)
# Tensor explorer for figure 05. Keys keep the exact case of each axis.
import json, re
from html import unescape

LANES = ['全局与基座', '01　多视角图像', '02　文本与动作 ID', '03　滚动 KV 缓存',
         '04　动作与视频生成', '05　价值与优势条件']
# Group | type | symbol | label | value | meaning | training / serving
TERMS = """0|S|B|批量大小|B = 同批样本数|形状的批量轴。沿此轴增加一个样本，会增加一份独立的上下文与动作序列。|训练按批组织样本，推理可合并多个请求。单台机器人也不必预设 B 的取值。
0|C|D_vlm|主干隐藏宽度|D_vlm = 4096|每个主干位置用 4096 个数表示。文本和投影后的视觉特征有相同宽度，才能沿序列轴拼接。|数值来自 Qwen3-8B 配置。图中假设 π₁ 沿用此宽度。
0|C|L|主干层数|L = 36|按 Qwen3-8B 配置，每层各保存自己的键和值。缓存随层数线性增长。|训练和推理经过同一组层。图中用 36 层估算推理缓存。
0|C|H_q|主干查询头数|H_q = 32|各查询头从不同角度检索上下文。按基座配置，32 × 128 = 4096。|训练和推理使用相同头数。生成专家的查询头数另用 H_q′ 表示。
0|C|H_kv|键值头数|H_kv = 8|主干每层有 8 个键头和 8 个值头。每组 4 个查询头共享一对键值头。|按基座配置，缓存只存 8 组键值，推理时无需为每个查询头各存一份。
0|C|GQA 4:1|分组查询注意力|H_q / H_kv = 32 / 8 = 4|每 4 个查询头共享一组 K、V。查询的多样性来自独立的查询投影。|相同层数、头维和精度下，KV 元素数为 32 组键值头方案的四分之一。
0|C|d_h|单个注意力头宽度|d_h = 128|主干每个头在每个位置有 128 维。图中专家查询也按可直接匹配主干键的宽度示意。|128 来自基座配置。专家内部是否另有对齐投影尚未确认。
0|C|V|基座词表大小|V = 151,936|Qwen3-8B 输出层对每个预测位置给出 151,936 个分数。这里的 V 表示词表规模。|图中假定词表沿用基座配置。π₁ 动作词表是否扩展尚未确认。
0|C|6|视觉窗口帧数|1 Hz × 6 帧|每个时点含多个视角，当前帧和前 5 帧相隔 1 秒，首尾跨度为 5 秒。|推理窗口填满后每秒换一帧。只有每帧 Token 数一致时，视觉长度才恒定。
0|C|16×16|视觉图块|ViT-g/16 · 16 × 16 像素|每个图块横纵各覆盖 16 个像素。对齐后的高和宽分别除以 16 得到图块网格。|训练与推理使用同一图块规格。输入分辨率可变，图块数也随之变化。
0|C|3|颜色通道|RGB = 3|图中按红、绿、蓝三个通道表示一个像素。最后一维为通道的写法是逻辑示意。|观测图像和未来监督帧都按 RGB 示意。推理无需未来帧。
0|C|2|两份缓存|2 = K + V 两组张量|堆叠后第二个轴区分键和值，每层各一份。这个维度不表示存储字节数。|训练中也计算键值。推理缓存估算还要乘每个元素的字节数。
0|C|1|标量轴|[B, 1]|批量中的每个样本各对应一个标量。保留长度为 1 的轴便于广播。|时间条件和优势分位数都可这样表示，具体实现也可压缩该轴。
1|S|N_cam|相机视角数|每个时点有 N_cam 个视角|一次采样同时采集的图像数，例如主相机和腕部相机。视角数与时间帧数分开计。|由机器人配置与可用相机决定。相同分辨率下，视角数加倍会使视觉序列加倍。
1|S|H|观测图像高度|H / 16 行 Patch|单张观测图像的像素行数。公式按高已对齐至 16 的倍数计算。|NaViT 可打包不同分辨率，实际按每幅图的有效高度计数。
1|S|W|观测图像宽度|W / 16 列 Patch|单张观测图像的像素列数。横向列数与纵向行数相乘得到图块总数。|训练和推理都可变分辨率。宽度变化会改变视觉计算量。
1|D|N_p|原始图块数|N_p = (H / 16) × (W / 16)|每帧每视角进入视觉编码器的图块数。图像边长先按图块大小对齐。|编码后若再合并图块，进入主干的 N_v 可能小于 N_p。
1|S|D_vit|视觉编码器宽度|单图特征 [N_p, D_vit]|每个 Patch 经视觉编码后的特征维数。投影层把它对齐到主干宽度。|图中不预设 π₁ 定制 ViT 的确切隐藏维度。
1|S|N_v|每帧每视角视觉长度|等长时 N_v = S_vis / (6 × N_cam)|一个视角在一个采样时刻最终送入主干的视觉 Token 数。|若各视角或帧长度不同，要逐项求和，不能把图块数直接当作最终长度。
1|D|S_vis|视觉序列总长度|S_vis = 6 × N_cam × N_v|将 6 个时点、所有视角的视觉向量沿序列轴排列。公式假设各视角等长。|推理只保留最近 6 帧。固定视角与单帧长度时，视觉缓存不随回合增长。
2|S|S_pre|前缀长度|前缀 ID [B, S_pre]|任务指令、计划、记忆、元数据和可选优势条件编码后的 Token 数。|计划与记忆可更新，文本前缀可能改变。缓存估算应考虑长度上限。
2|S|S_out|输出序列长度|输出 ID [B, S_out]|主干待预测的推理文本和离散动作位置数。图中只展示对应位置的输出分数。|训练可并行计算多个位置。推理按需逐步生成文本，连续动作走生成专家。
2|D|S_ctx|主干上下文总长度|S_ctx = S_pre + S_vis + S_out|把前缀、视觉和已用输出位置沿序列维拼接。该轴同时决定每层缓存的长度。|图中是完整序列视图。推理只缓存已可见的位置，文本增长时总长度仍可变化。
3|D|K / V|注意力键与值|每层各 [B, 8, S_ctx, 128]|查询与键 K 匹配得到注意力权重，再按权重汇聚值 V。两位专家都能单向读取主干键值。|训练时专家梯度止于共享接口。推理时复用已有主干状态。
3|D|1/6|单次滚动量|每秒换入 N_cam × N_v 个 Token|窗口填满后，移除最旧时点的全部视角，再加入当前时点。|六帧等长时替换视觉部分的六分之一。文本前缀不参加这次驱逐。
3|D|144 KiB|主干每样本每 Token 显存|36 × 2 × 8 × 128 × 2 B = 144 KiB/Token|依次乘层数、键值两份、键值头数、头维和 BF16 字节数。这里 B 指字节。|主干缓存约为 144 KiB × B × S_ctx，此处 B 为批量。未计专家、权重和分配开销。
3|S|BF16|估算用的数值精度|16 bit = 2 字节 / 元素|这里选用 BF16 计算主干缓存的理论占用。改变存储精度会改变字节数。|这是估算条件，π₁ 的实际服务精度未据此确定。
4|S|T|动作块步数|每块 T 个控制时点|一次生成的动作序列包含多少步。单步动作维数由 d 表示。|推理省去未来视频后，动作查询仍有 T 个位置。步数不等于秒数。
4|S|d|单步动作维度|每个时点 d 个控制量|由机器人自由度和控制表示决定，可包含关节、夹爪和底盘指令。|同一控制接口下，加噪动作、动作速度场和最终动作块都保留 d 维。
4|S|τ|流匹配时间|τ ∈ [0, 1]，形状 [B, 1]|表示样本处于噪声与目标之间的哪个位置，供归一化层调制特征。|训练采样时间条件，推理沿积分路径更新。它与机器人控制时钟分开计量。
4|D|a_τ|加噪动作块|a_τ  [B, T, d]|流匹配路径上某个时刻的动作状态。投影后，每步由 d 维变为 D_gen 维。|训练从目标动作与噪声构造样本，推理从噪声开始逐步积分。
4|S|D_gen|生成专家隐藏维度|动作特征 [B, T, D_gen]|动作和视频经过各自投影后使用共同的特征宽度，便于联合处理。|推理去掉视频位置，动作隐藏宽度不变。具体数值以实现为准。
4|S|T_f|未来视频帧数|未来帧序列长度 T_f|预测时域内每个视角的未来图像数量，由采样率和时间跨度共同决定。|仅作训练监督。+4 s 为官网展示时点，不能据此推算帧数。
4|S|H_f|未来帧高度|未来图像 H_f × W_f|冻结视频 VAE 输入的像素高度，可与当前观测高度 H 不同。|仅训练使用，压缩后对应潜空间高度 h_f。
4|S|W_f|未来帧宽度|未来图像 H_f × W_f|未来监督图像的像素宽度。它与当前观测宽度 W 分别标记。|仅训练使用，压缩后对应潜空间宽度 w_f。
4|S|t_f|潜空间时间长度|T_f → t_f|视频编码后保留的时间位置数。具体压缩比例取决于 VAE。|仅参与训练期的视频去噪，推理可跳过。
4|S|h_f|潜空间高度|H_f → h_f|视频 VAE 编码后每个视角的纵向网格数，展平时并入序列轴。|仅训练使用，实际下采样倍率未假定。
4|S|w_f|潜空间宽度|W_f → w_f|视频 VAE 编码后每个视角的横向网格数，与高度相乘得到空间位置数。|仅训练使用，实际下采样倍率未假定。
4|S|c_vae|潜变量通道数|每个潜位置有 c_vae 个分量|冻结视频 VAE 对每个时空位置输出的通道数。潜变量再投影到 D_gen 维。|视频速度场按相同通道数预测。部署时省去这条分支。
4|D|S_vid|未来视频序列长度|S_vid = t_f × N_cam × h_f × w_f|按一个潜空间位置对应一个 Token 估算。若再做时空分块，需要重新计数。|训练与动作联合建模，推理令 S_vid = 0，省去全部视频查询。
4|D|Q_gen|生成专家的注意力查询|[B, H_q′, T + S_vid, 128]|动作与视频查询读取共享主干 KV 和生成专家自己的 KV。掩码让动作不依赖未来视频。|推理只保留 [B, H_q′, T, 128]。头维按与基座直接对齐示意。
4|S|H_q'|生成专家查询头数|Q_gen 的第 2 个轴|生成专家并行查询上下文的头数。符号上的撇号用于和主干 H_q 区分。|推理裁剪序列长度，查询头数仍用同一个符号表示。
4|D|v_a|动作速度场|v_a  [B, T, d]|模型估计流匹配路径上动作状态的变化方向。该速度指生成过程中的导数。|训练拟合目标速度场，推理用它进行 ODE 积分。
4|D|a'|最终连续动作块|a′  [B, T, d]|对动作速度场积分得到的控制序列，每步含 d 个控制量。|推理时按最新上下文持续生成动作块，可驱动机械臂、夹爪或底盘。
4|D|v_z|视频潜空间速度场|v_z  [B, S_vid, c_vae]|预测未来视频潜变量在生成路径上的变化方向，用于监督对场景动态的学习。|仅训练使用。动作查询不读取未来视频，因此推理可跳过。
4|C|+4 s|未来画面示例|当前观测后 4 秒|官网示例展示这个时点的未来画面。模型的固定预测长度不能从单个示例确定。|视频提供训练监督，执行动作时无需合成该帧。
5|S|S_val|价值查询长度|价值输入 [B, S_val, D_val]|价值专家为状态或状态与动作组合构造的查询位置数，具体布局未假定。|训练时查询主干缓存，推理时关闭价值专家。
5|S|D_val|价值专家隐藏宽度|单个查询有 D_val 个分量|每个价值查询位置的特征维数，独立于主干与生成专家的宽度。|仅训练使用，图中保留符号。
5|D|V(s)|状态价值分布|分桶示意 [B, K_bins]|给定状态 s，估计沿参考策略继续行动可获得的回报分布。|与 Q 联合训练，辅助评估动作的相对好坏。推理时关闭。
5|D|Q(s,a)|动作价值分布|分桶示意 [B, K_bins]|给定状态 s 和候选动作块 a，估计执行该动作后的回报分布。|用于训练期计算动作的优势分位数。推理无需运行价值专家。
5|S|K_bins|回报分桶数|每个分布 K_bins 个类别|按离散分桶表示回报分布时，最后一维为桶数。实际分布参数化和桶数需实现确认。|价值分支仅参与训练，部署不保留该输出。
5|D|Advantage q|优势分位数|q ∈ [0, 1]，形状 [B, 1]|衡量给定状态下动作相对其他选择的优劣。越接近 1，表示相对表现越好。|训练时在线计算并作为策略条件。推理可指定条件，无需现场运行价值专家。"""

# Lane and column identify the conversion. The suffix v distinguishes video.
CONVERSIONS = {
 '11': ('采样多视角视频','每个样本取连续六个采样时点。各视角的 RGB 图像按时间、相机和像素轴组织。'),
 '12': ('视觉图块编码','将每幅对齐图像切为 16 × 16 的图块。ViT 编码后，把时间、视角和图块索引合并为一个序列轴。'),
 '13': ('对齐主干宽度','视觉特征经过对齐投影，每个位置得到 4096 维向量。若有图块合并，最终长度按 N_v 计算。'),
 '14': ('计算视觉序列长度','等长示例中，六帧依次贡献 N_cam × N_v 个位置。可变长度打包时改为逐帧逐视角求和。'),
 '21': ('文本与动作编码','把任务条件和输出目标分别编码为整数 ID。离散动作是训练监督的一部分。'),
 '22': ('查表获得词嵌入','用每个 ID 查嵌入表，两个序列的长度分别保持不变，末尾都增加一个隐藏维。'),
 '23': ('拼接主干上下文','拼接前缀、视觉与输出位置，隐藏宽度不变。训练时使用因果掩码，解码时逐步追加可用位置。'),
 '24': ('计算词表分数','选取输出位置的隐藏向量，映射到假设沿用的基座词表。最后一维给出每个候选 Token 的未归一化分数。'),
 '31': ('逐层读取上下文','每层接收主干隐藏向量，分别投影到查询、键和值。图中显示完整上下文，解码可只处理新位置。'),
 '32': ('投影为键与值','将每个位置的特征映射为 8 个键头和 8 个值头，每头 128 维。两个张量的形状相同。'),
 '33': ('汇总共享缓存','逻辑上沿层和键值两个轴堆叠。各层的 K 和 V 供专家读取，训练时专家梯度不回传至主干。'),
 '34': ('更新六帧窗口','推理时每秒淘汰最早的多视角观测，再写入一帧。等长时仅替换视觉部分的六分之一。'),
 '41': ('构造动作流状态','取 T 步动作和噪声，在时间 τ 构造加噪状态。每个样本的时间条件按标量示意。'),
 '42': ('连续动作投影','把每一步的 d 个控制量投影到生成专家宽度，再用时间条件调制归一化层。动作步数保持不变。'),
 '43': ('推理期动作查询','从动作嵌入生成多头查询。动作不依赖未来视频，推理序列只保留 T 个位置。'),
 '44': ('积分生成控制序列','从噪声出发，根据速度场逐步更新动作状态。积分完成后得到可执行的连续动作块。'),
 '41v': ('取得未来监督帧','训练时按视角收集未来图像，组成视频编码器的输入。+4 秒只是示例时点。'),
 '42v': ('压缩未来视频','冻结的 Video VAE 把时间与空间压缩成潜网格，每个位置含 c_vae 个通道。推理跳过。'),
 '42p': ('展平与加噪投影','把时间、视角和空间网格合并为 S_vid 个位置。对潜变量加噪并投影至动作分支相同的宽度。'),
 '43v': ('训练期联合查询','动作和视频查询拼接后读取主干及本专家的键值。视频可访问动作，动作不能访问未来视频。'),
 '44v': ('预测视频速度场','训练时把视频位置映射回潜空间通道，学习场景如何演化。部署时省去整个视频预测过程。'),
 '51': ('构造价值查询','训练时，状态与动作条件形成价值专家的查询序列。长度和宽度均用符号表示。'),
 '52': ('复用主干缓存','价值专家单向读取主干各层可见的键值。图中列出可共享的缓存形状，实际读取按层执行。'),
 '53': ('估计两种价值分布','按分桶表示示意，状态价值和动作价值分别输出一组回报分数。推理时无需计算。'),
 '54': ('反馈优势分位数','训练时根据价值估计计算每个样本的相对优势，作为策略条件。部署时可指定目标分位数。')
}
def enrich_diagram():
    terms,stages={},{}
    for row in TERMS.splitlines():
        lane,kind,key,label,value,body,note=row.split('|')
        assert key not in terms
        terms[key]=dict(group=int(lane),kind={'C':'实证参数','S':'符号变量','D':'衍生张量'}[kind],
                        label=label,value=value,body=body,note=note)
    aliases={key:key for key in terms}
    aliases.update({'4096':'D_vlm','36':'L','32':'H_q','8':'H_kv','128':'d_h','151,936':'V',
                    '151936':'V','1 Hz':'6','ViT-g/16':'16×16','16':'16×16','KV':'K / V',
                    'K':'K / V','GQA':'GQA 4:1','H_q′':"H_q'",'a′':"a'",'0':'S_vid','q':'Advantage q'})
    choices='|'.join(map(re.escape,sorted(aliases,key=len,reverse=True)))
    pattern=re.compile(r'(?<![.a-zA-Z_0-9])(?:'+choices+r')(?![.a-zA-Z_0-9])')
    found=set()
    def annotate(raw,stage):
        def token(m):
            word=m.group()
            key=aliases[word]
            if word=='V' and 'K' in raw:
                key='K / V'
            found.add(key)
            if stage and key not in stage['keys']:
                stage['keys'].append(key)
            return f'<tspan class="var-tok" data-var="{key}">{escape(word)}</tspan>'
        return pattern.sub(token,escape(raw))
    # Only figure 05 has interactive captions. Leave titles, page numbers and
    # column numbers untouched, even when they look like tensor dimensions.
    for i,part in enumerate(out):
        match=re.fullmatch(r'<text x="([.0-9]+)" y="([.0-9]+)"([^>]*)>(.*?)</text>',part)
        if not match: continue
        x,y=map(float,match.group(1,2))
        if y<148 or 220<y<260: continue
        raw=unescape(match[4])
        key=''
        stage=None
        if 270<=y<810:
            lane=1+sum(y>=a for a in (358,446,542,729))
            column=1+sum(x>=a for a in (420,830,1244))
            key=str(lane)+str(column)
            if lane==4 and y>623: key+='p' if y==709 else 'v'
            title,body=CONVERSIONS[key]
            stage=stages.setdefault(key,dict(group=lane,column=column,label=title,body=body,keys=[],value=''))
            part=part.replace('<text ',f'<text data-stage="{key}" ')
            if 'class="mono"' in part:
                stage['value']=raw.lstrip('→ ')
                if key!='42p':
                    assert out[i-1].startswith('<rect ') and 'height="32"' in out[i-1]
                    out[i-1]=out[i-1].replace('<rect ',f'<rect data-stage="{key}" ')
        out[i]=part.split('>',1)[0]+'>'+annotate(raw,stage)+'</text>'
    stages['34']['value']='ΔS = N_cam × N_v / 帧'
    stages['42p']['keys']=['B','t_f','N_cam','h_f','w_f','c_vae','S_vid','D_gen']
    assert found==terms.keys(), terms.keys()-found
    assert stages.keys()==CONVERSIONS.keys() and all(s['value'] and s['keys'] for s in stages.values())
    return json.dumps(dict(terms=terms,stages=stages,lanes=LANES),ensure_ascii=False).replace('<',r'\u003c')

EXPLORER = r"""
<style>
[hidden]{display:none!important}
#tools,#tip,#drawer{box-sizing:border-box;position:fixed;color:#14253e;font:14px/1.55 "PingFang SC","Hiragino Sans GB",sans-serif}
button,input{font:inherit;color:inherit}
button{border:0;background:none;cursor:pointer}
button:focus-visible,input:focus-visible{outline:2px solid #5178e3;outline-offset:2px}
body.live svg [data-stage],body.live svg .var-tok{cursor:help;pointer-events:all}

rect.stage-on{stroke:#6879d9;stroke-width:2px}
#tools{z-index:1;display:flex;align-items:center;gap:14px;transform:translate(-100%,-50%);white-space:nowrap;color:#52657d;font-size:clamp(12px,1vw,15px)}
#open{font-weight:600;color:#304da9;background:#fff;border:1px solid #c9d7f9;border-radius:20px;padding:4px 14px;box-shadow:0 2px 6px #213a6009}
#open:hover,#close:hover,#unpin:hover,.entry:hover,.entry.active{background:#eaf0ff}
#drawer,#tip{background:rgba(255,255,255,.975);border:1px solid #d2deef;box-shadow:0 10px 42px #162e5926,0 2px 5px #162e590b;backdrop-filter:blur(14px)}
#tip{z-index:4;width:min(358px,calc(100vw - 20px));padding:16px 18px 12px;border-radius:16px;overflow:auto;overflow-wrap:anywhere;pointer-events:none;overscroll-behavior:contain}
#tip.pinned{pointer-events:auto;border-color:#98afe8}
.row{display:flex;align-items:center;gap:9px}
#symbol{font-size:19px;line-height:1.4;color:#273d85}
#badge{background:#eaf0ff;color:#304da9;font-size:12px;font-weight:600;padding:3px 8px;border-radius:8px;white-space:nowrap}
#badge[data-kind="符号变量"]{color:#745011;background:#fff4df}
#badge[data-kind="衍生张量"]{color:#007969;background:#e4f7f3}
#unpin,#close{margin-left:auto;font:22px/1 sans-serif;border-radius:50%;width:30px;height:30px;flex-shrink:0;color:#52657d}
#scope,#hint,#matches{color:#60738b;font-size:12px}
#scope{margin-top:3px}
#formula{display:block;margin:10px 0;padding:9px 11px;background:#f1f5fc;border-radius:9px;font-weight:600;line-height:1.5;color:#273d85}
#note{margin:7px 0 10px;color:#375374}
#hint{display:block;border-top:1px solid #e1e8f1;padding-top:8px}
#drawer{z-index:3;right:10px;width:min(356px,calc(100vw - 20px));display:flex;flex-direction:column;border-radius:18px;overflow:hidden}
#drawer header{padding:15px 16px 10px;border-bottom:1px solid #e1e8f1}
#drawer strong{font-size:18px}
#search{box-sizing:border-box;width:100%;margin:11px 0 3px;padding:8px 12px;border-radius:9px;border:1px solid #ccd9eb;background:#f8fafc}
#list{overflow:auto;padding:0 10px 12px;overscroll-behavior:contain;scrollbar-width:thin}
#list h3{margin:0;position:sticky;top:0;background:white;padding:12px 10px 7px;font-size:13px;color:#304da9}
.entry{width:100%;display:flex;align-items:baseline;gap:8px;justify-content:space-between;text-align:left;padding:8px 10px;border-radius:8px}
.entry b{font-size:14px;color:#283f8b}
.entry span{font-size:13px;color:#52657d}
@media(max-width:930px),(max-height:530px){#tools span{display:none}#open{padding:2px 9px}}
@media(max-width:580px),(max-height:330px){#open{font-size:10px;line-height:1.25;padding:0 6px}#tip{font-size:12px;padding:10px 12px}#symbol{font-size:15px}#drawer header{padding:7px 12px}#search{margin:5px 0;padding:4px 8px}}
@media print{#tools,#drawer,#tip,#marks{display:none!important}.var-tok.active{text-decoration:none}rect.stage-on{stroke:none}}
</style>
<div id="tools" hidden><span>悬停查变量 · 点击固定</span><button id="open" aria-controls="drawer" aria-expanded="false">全部变量速查表</button></div>
<aside id="drawer" hidden aria-label="全部变量速查表">
<header><div class="row"><strong>全部变量速查表</strong><button id="close" aria-label="关闭速查表">×</button></div>
<input type="search" id="search" autocomplete="off" aria-label="搜索变量" placeholder="搜索符号、数值或中文含义">
<div id="matches" aria-live="polite"></div></header><div id="list"></div></aside>
<div id="tip" role="tooltip" hidden>
<div class="row"><strong class="mono" id="symbol"></strong><span id="badge"></span><button id="unpin" aria-label="取消固定" hidden>×</button></div>
<div id="scope"></div><div class="mono" id="formula"></div><div id="meaning"></div><div id="note"></div><span id="hint"></span></div>
<script id="tensor-data" type="application/json">__DATA__</script>
<script>
(()=>{
const $=id=>document.getElementById(id), svg=document.querySelector('svg');
const tokens=Array.from(svg.querySelectorAll('.var-tok'));
if(new URLSearchParams(location.search).get('static')==='1'){
  // Recreate the original text runs, including kerning across token boundaries.
  for(const el of svg.querySelectorAll('text')) el.textContent=el.textContent;
  return;
}
const {terms,stages,lanes}=JSON.parse($('tensor-data').textContent);
const tools=$('tools'),tip=$('tip'),drawer=$('drawer'),list=$('list'),search=$('search');
// Chrome may round glyph advances at tspan boundaries. Paint each label in
// one run while leaving its semantic spans in place for selection and hit testing.
for(const run of new Set(tokens.map(t=>t.parentElement))){
  const ink=run.cloneNode(false);
  ink.removeAttribute('data-stage');
  ink.setAttribute('aria-hidden','true');
  ink.style.cssText='pointer-events:none;user-select:none';
  ink.textContent=run.textContent;
  run.before(ink);
  run.setAttribute('fill','transparent');
}
const marks=document.createElementNS(svg.namespaceURI,'g');
marks.id='marks'; marks.style.pointerEvents='none'; svg.append(marks);
document.body.classList.add('live');
let selected=null, pinned=false, visibleTop=0, visibleEnd=Infinity;
function clear(){
  selected=null; pinned=false; tip.hidden=true; tip.classList.remove('pinned');
  marks.replaceChildren();
  document.querySelectorAll('.active,.stage-on').forEach(n=>n.classList.remove('active','stage-on'));
}
function highlight(key,stage){
  if(stage){
    for(const el of svg.querySelectorAll('rect[data-stage]'))
      el.classList.toggle('stage-on',el.dataset.stage===key);
    return;
  }
  for(const n of tokens){
    if(n.dataset.var!==key) continue;
    n.classList.add('active');
    const b=n.getBBox(),m=document.createElementNS(svg.namespaceURI,'rect');
    for(const [a,v] of Object.entries({x:b.x-2,y:b.y-1,width:b.width+4,height:b.height+2,rx:4,fill:'#f9c43d',opacity:0.29}))
      m.setAttribute(a,v);
    const underline=m.cloneNode(false);
    underline.setAttribute('y',b.y+b.height-1);
    underline.setAttribute('height',1.7);
    underline.setAttribute('opacity',1);
    underline.setAttribute('fill','#eea81d');
    marks.append(m,underline);
  }
  for(const n of list.querySelectorAll('.entry')) n.classList.toggle('active',n.dataset.var===key);
}
function place(){
  if(!selected) return;
  const b=selected.getBoundingClientRect(), x=(b.left+b.right)/2;
  const top=Math.min(visibleTop+9,innerHeight-10), end=Math.min(innerHeight,visibleEnd)-9;
  tip.style.maxHeight=Math.max(1,end-top)+'px';
  const w=tip.offsetWidth,h=tip.offsetHeight;
  let left=x+16, y=b.bottom+12;
  if(selected.closest('#drawer')){
    left=drawer.getBoundingClientRect().left-w-10; y=b.top-h/2+16;
    if(left<9) y=b.top>innerHeight/2 ? b.top-h-8 : b.bottom+8;
  }else{
    if(left+w>innerWidth-10) left=x-w-16;
    if(y+h>end) y=b.top-h-12;
    if(y<top && b.bottom+12+h>end) y=b.top-h/2;
  }
  tip.style.left=Math.max(9,Math.min(innerWidth-w-9,left))+'px';
  tip.style.top=Math.max(top,Math.min(end-h,y))+'px';
}
function layout(){
  const u=Math.min(innerWidth/1600,innerHeight/960);
  tools.style.left=((innerWidth-1600*u)/2+1260*u)+'px';
  tools.style.top=Math.max(tools.offsetHeight/2+2,(innerHeight-960*u)/2+34*u)+'px';
  drawer.style.top=(visibleTop+9)+'px';
  drawer.style.bottom=(Math.max(0,innerHeight-visibleEnd)+9)+'px';
  place();
}
function show(el,lock=false){
  if(!el){clear();return}
  if(el===selected && pinned===lock) return;
  clear();selected=el;pinned=lock;
  const stage=!!el.dataset.stage,key=stage?el.dataset.stage:el.dataset.var;
  const info=stage?stages[key]:terms[key];
  $('symbol').textContent=stage?info.label:key;
  const badge=$('badge');
  badge.textContent=badge.dataset.kind=stage?'张量转换':info.kind;
  $('scope').textContent=lanes[info.group]+'  /  '+(stage?'阶段 '+info.column+' · '+['输入','编码与投影','内部张量','输出与更新'][info.column-1]:info.label);
  $('formula').textContent=info.value;
  $('meaning').textContent=info.body;
  $('note').textContent=stage?'涉及变量　'+info.keys.join('  ·  '):info.note;
  $('hint').textContent=lock?'已固定　·　按 Esc 或点击空白解除':'点击固定　·　按 Esc 关闭';
  $('unpin').hidden=!lock; tip.classList.toggle('pinned',lock);
  tip.hidden=false;tip.scrollTop=0;highlight(key,stage);place();
}
function hit(target){return target.closest('.var-tok,.entry,[data-stage]')}
document.addEventListener('pointerover',e=>{
  if(!pinned && e.pointerType!=='touch') show(hit(e.target));
});
document.documentElement.addEventListener('pointerleave',()=>{if(!pinned)clear()});
document.addEventListener('click',e=>{
  if(e.target.closest('#tip,#tools,#close'))return;
  const el=hit(e.target);
  if(!el || (pinned && selected===el))clear();else show(el,true);
});
function filter(){
  clear();list.replaceChildren();
  const norm=s=>s.toLowerCase().replace(/[′’]/g,"'").replace(/[,\s]/g,'');
  const typed=search.value.trim().replace(/[′’]/g,"'");
  const exact=Object.hasOwn(terms,typed);
  const q=norm(typed);let total=0;
  lanes.forEach((name,i)=>{
    const rows=Object.entries(terms).filter(([key,v])=>v.group===i &&
      (exact ? key===typed : norm([key,v.label,v.value,v.kind,name].join(' ')).includes(q)));
    if(!rows.length)return;
    const h=document.createElement('h3');h.textContent=name+'　'+rows.length;list.append(h);
    for(const [key,v] of rows){
      const btn=document.createElement('button');btn.className='entry';btn.dataset.var=key;
      const sym=document.createElement('b'),label=document.createElement('span');
      sym.className='mono';sym.textContent=key;label.textContent=v.label;
      btn.append(sym,label);list.append(btn);total++;
    }
  });
  list.scrollTop=0;
  $('matches').textContent=total?'共 '+total+' 项　·　悬停联动图中位置，点击固定':'没有匹配项，请尝试其他名称';
}
function toggleDrawer(open){
  clear();drawer.hidden=!open;$('open').setAttribute('aria-expanded',String(open));
  if(open){search.value='';filter();search.focus({preventScroll:true})}
  else $('open').focus({preventScroll:true});
}
$('open').onclick=()=>toggleDrawer(drawer.hidden);
$('close').onclick=()=>toggleDrawer(false);
$('unpin').onclick=clear;search.oninput=filter;
list.addEventListener('focusin',e=>{if(!pinned&&e.target.matches('.entry'))show(e.target)});
list.onscroll=()=>{if(!pinned)clear()};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){if(selected)clear();else if(!drawer.hidden)toggleDrawer(false)}
});
window.addEventListener('resize',layout);
// When only part of the iframe is on screen, constrain the cards to that slice.
if(parent!==window){
  window.addEventListener('message',e=>{
    if(e.source!==parent)return;
    if(e.data?.type==='tensor-dismiss'){clear();return}
    if(e.data?.type!=='tensor-view')return;
    const {top,end}=e.data;
    if(!Number.isFinite(top)||!Number.isFinite(end)||end<=top)return;
    visibleTop=Math.max(0,top);visibleEnd=end;layout();
  });
  parent.postMessage({type:'tensor-ready'},'*');
}
tools.hidden=false;layout();
})();
</script>"""

# 05 • logical shapes. All widths/lengths below refer to the 1600 × 960 viewBox.
start(4)
tag(1187,63,369,'按基座配置推导  ·  专家张量为示意',S,False,37,18)
card(44,116,1512,102)
tag(62,128,110,'实证参数',I,True,32)
t(189,150,'Qwen3-8B',18,I,650)
t(305,150,'D_vlm = 4096  L = 36  H_q = 32  H_kv = 8  d_h = 128  V = 151,936',16,N,600,mono=True,mw=712)
t(1020,150,'GQA 4:1',17,I,600)
line(1113,132,1113,156)
t(1131,150,'π₁  ·  ViT-g/16  (16×16 Patch)   /   1 Hz × 6 帧',17,I,620,mw=407)
line(63,166,1536,166)
box(62,175,110,32,S,16);mid(117,197,'符号变量',16,S,650)
t(189,197,'B 批量　N_cam 视角数　H×W 可变分辨率　N_v 每帧每视角 Token 数　T 动作步数　d 动作维度　D_vit / D_gen / D_val 隐藏维度　S_vid 视频隐变量数　K_bins 价值分桶数',16,S,550,mw=1348)

# The widths leave three fixed gutters for arrows.
cols=[(65,312),(420,367),(830,371),(1244,291)]
for j,(x,w) in enumerate(cols):
    rect(x,232,30,26,N,r=6)
    mid(x+15,251,str(j+1),16,W,650,mono=True)
    t(x+42,252,['多模态输入与查询','编码与投影','主干、共享 KV 与专家注意力','输出与更新'][j],20,N,650,mw=w-43)
def band(y,h,c):
    rect(44,y,1512,h,W,pal[c][1],14)
    rect(44,y+12,6,h-24,c,r=3)
def flow(y,c,indices=(0,1,2)):
    for j in indices:
        x,w=cols[j]
        arrow(x+w+10,y,cols[j+1][0]-10,y,c,2.3)
def label(j,y,s,c=N,size=17):
    x,w=cols[j]
    t(x,y,s,size,c,600,mw=w)
def shape(j,y,s,c,size=17,solid=False):
    x,w=cols[j]
    rect(x,y,w,32,c if solid else pal[c][0],r=9)
    mid(x+w/2,y+22,s,size,W if solid else c,600,mono=True,mw=w-12)
def cell(j,y,title,formula,c,fs=17,solid=False):
    label(j,y+26,title,c if j==0 else N,18 if j==0 else 17)
    shape(j,y+37,formula,c,fs,solid)
# 1. Equal resolution, aligned patches and equal token counts for each view.
band(270,80,V);flow(321,V)
cell(0,270,'多视角图像  ·  VIDEO','[B, 6, N_cam, H, W, 3]',V)
cell(1,270,'ViT-g/16  ·  NaViT 打包','[B, 6·N_cam·N_p, D_vit]',V)
cell(2,270,'投影到 VLM  ·  N_p = (H/16)(W/16)','[B, S_vis, 4096]',V,18,True)
cell(3,270,'视觉序列  ·  等长视角示例','S_vis = 6·N_cam·N_v',V)
# 2. Full-sequence training view with the output slice selected for logits.
band(358,80,V);flow(410,V)
cell(0,358,'文本前缀 ID + 推理及离散动作 ID','[B, S_pre] + [B, S_out]',V)
cell(1,358,'Token Embedding  ·  前缀与输出','[B,S_pre,4096] / [B,S_out,4096]',V,16)
cell(2,358,'拼接  ·  S_ctx = S_pre + S_vis + S_out','[B, S_ctx, 4096]',V,18,True)
cell(3,358,'36 层主干 → 输出位置 Logits','[B, S_out, 151936]',V)
# 3. K/V are per layer. The stacked form specifies element count, not layout.
band(446,88,I);flow(498,I)
cell(0,450,'共享滚动 KV  ·  各层输入','[B, S_ctx, 4096]',I)
cell(1,450,'GQA 投影  ·  单层 K、V 各为','[B, 8, S_ctx, 128]',I)
cell(2,450,'36 层合计  ·  第二维区分 K 与 V','[36, 2, B, 8, S_ctx, 128]',I,17,True)
label(3,475,'每秒替换视觉窗口的 1/6',I,18)
for u in range(6):
    rect(1244+u*49,487,42,11,I if u<5 else G,r=3,attr='data-stage="34"')
label(3,522,'换入与换出各 N_cam·N_v 个 Token',S,16)
# 4. The two streams share attention at training time.
band(542,179,G)
flow(595,G,(0,1,2))
flow(681,G,(0,2))
# During training both streams feed the joint query. Inference only needs actions.
path('M808 595V680H820',G,2,True)
path('M792 703H808V680',G,2)
dot(808,680,3.4,G)
dot(808,595,3.4,G)
for j in (0,1,3):
    x,w=cols[j];line(x,623,x+w,623)
cell(0,542,'生成专家  ·  加噪动作与时间步','a_τ [B, T, d]   τ [B, 1]',G)
cell(1,542,'连续投影 + AdaRMSNorm 时间调制','[B, T, D_gen]',G)
cell(3,542,'v_a [B, T, d] → ODE 积分','a′ [B, T, d]',G,18,True)
label(0,655,'未来视频  ·  +4 s 示例，仅训练',G,18)
shape(0,667,'[B, T_f, N_cam, H_f, W_f, 3]',G,16)
label(1,647,'冻结 Video VAE → 展平、加噪与投影')
shape(1,653,'[B, t_f, N_cam, h_f, w_f, c_vae]',G,16)
rect(420,687,367,30,'transparent',attr='data-stage="42p"')
mid(603,709,'→ [B, S_vid, D_gen]',17,G,600,mono=True)
label(2,568,'Q_gen  ·  推理时只保留动作查询',G)
shape(2,579,"[B, H_q′, T, 128]",G,17,True)
label(2,650,'Q_gen  ·  训练时联合处理动作与视频',N)
shape(2,661,"[B, H_q′, T+S_vid, 128]",G)
label(2,713,'读取 VLM KV (S_ctx) ∥ Gen KV',I,16)
label(3,655,'视频速度场  ·  推理时跳过',G,17)
shape(3,667,'v_z [B, S_vid, c_vae]',G)
# 5. Distributional value heads and the scalar quantile used for conditioning.
band(729,81,A);flow(781,A)
cell(0,729,'价值专家  ·  状态 / 动作查询','[B, S_val, D_val]',A)
cell(1,729,'单向读取主干 KV  ·  与生成专家共享','[36, 2, B, 8, S_ctx, 128]',I)
cell(2,729,'V(s) 和 Q(s,a)  ·  分布输出各为','[B, K_bins]',A)
cell(3,729,'优势分位数 q  ·  回写策略条件','Advantage q [B, 1]',A,17,True)

card(44,823,1512,82)
for x in (510,1021):line(x,839,x,888)
tag(64,836,66,'训练',A,True,27,16)
t(142,856,'动作 + 视频 + 价值专家',18,N,630)
icon(66,870,'cut',R,.72);t(99,889,'Stop-Gradient  ·  两个专家均在主干 KV 处截断梯度',16,R,600,mw=400)
tag(532,836,66,'推理',G,True,27,16)
t(611,856,'S_vid = 0，关闭价值专家',18,G,620)
t(532,889,'视觉窗口固定 6 帧，高频输出动作块 a′ [B, T, d]',17,N,550)
t(1042,856,'主干 KV 估算  ·  BF16 每样本每 Token 144 KiB',18,I,650,mw=494)
t(1042,889,'固定视角与每帧长度、限制文本长度后，缓存与单步开销有上限。',16,S,500,mw=494)
save(4)

# Article data. Self-contained so rebuilding never needs the original notes.

MODULES = """架构组件|初始化与独立权重|输入与注意力机制|输出与核心作用
理解主干（Understanding Backbone）|8B Qwen3 纯语言模型 + 从零训练定制 ViT|接收多模态交错序列 · 当前帧图像、滚动视觉记忆、RUNNING CONTEXT（<plan>/<memory>）、GOAL、METADATA（质量/速度标记）、ADVANTAGE 标签|输出任务级推理（Thinking / Plan 清单 / Memory 物体状态追踪）、运动级推理（<think> 描述下一步夹爪/底盘动作）以及离散动作 token
生成专家（Generation Expert）|独立 MoT 权重，从零训练|直接 attend 至理解主干的 KV Cache，并输入高斯噪声|基于条件流匹配（Conditional Flow Matching）在同一序列中联合生成连续动作块 a' ∈ ℝ^(T×d)（关节角、夹爪、底盘速度）与未来视频隐变量（+4 秒为展示时点）（对接冻结的视频 VAE）
价值专家（Value Expert）|独立 MoT 权重|直接 attend 至理解主干的 KV Cache|预测分布价值函数（V）与动作价值函数（Q），在训练期在线计算 Advantage，实现高算效的优势条件强化学习"""

HORIZON = """模型 / 变体|吞吐量（Successes / hr）|平均任务进度（Task Progress）|50% 任务进度时域（Horizon）|相对 π₀.₇ 倍数
π₀（2024.10）|2.09|21.95%|7 秒|0.18×
π₀.₅（2025.04）|3.34|26.85%|8 秒|0.21×
π₀.₆（2025.11）|5.47|43.80%|24 秒|0.62×
π₀.₇（2026.04）|9.94|54.00%|39 秒|1.00×
π₁-dev1（研发中期版 1）|16.34|62.65%|1 分 11 秒（71 秒）|1.82×
π₁-dev2（研发中期版 2）|20.59|64.95%|2 分 10 秒（130 秒）|3.33×
Fable 5.2（Anthropic，PI 评测框架）|2.35|42.05%|20 秒|0.51×
GPT-6.2 Astra（OpenAI，PI 评测框架）|4.59|51.55%|32 秒|0.82×
π₁（移除推理模块消融）|—|—|3 分 40 秒（220 秒）|5.64×（较完整版缩短 1.9×）
π₁（替换为现成 VLM 主干消融）|—|—|1 分 33 秒（93 秒）|2.38×（较完整版缩短 4.4×）
π₁（最终完整版，2026.12）|30.57|80.90%|6 分 53 秒（413 秒）|10.59×（较 π₀.₅ 提升 51.6×）"""

ABLATIONS = """任务类别|消融配置|吞吐量（Successes / hr）|与完整版差值|任务进度（%）|与完整版差值
长程任务|完整版 π₁|9.8|基准|78.7%|基准
长程任务|移除多层级推理（No reasoning）|6.5|-3.3（-33.7%）|71.3%|-7.4 pct
长程任务|替换为现成 VLM 主干（Qwen3-VL）|3.4|-6.4（-65.3%）|58.8%|-19.9 pct
短程任务|完整版 π₁|49.9|基准|83.4%|基准
短程任务|移除强化学习（No RL / 无优势条件）|44.8|-5.1（-10.2%）|79.2%|-4.2 pct
短程任务|移除视频协同训练（No video co-training）|44.0|-5.9（-11.8%）|76.2%|-7.2 pct
短程任务|移除多层级推理（No reasoning）|41.7|-8.2（-16.4%）|78.3%|-5.1 pct
短程任务|替换为现成 VLM 主干（Qwen3-VL）|36.4|-13.5（-27.1%）|73.2%|-10.2 pct"""

VLM = """模型|通用公开基准 （38 项 Public）|任务规划 （EgoPlan-2 等 5 项）|指向与定位 （VABench-Point 等 9 项）|空间理解 （RoboSpatial / VSI 等 5 项）
Gemini 4 Carbon|82.1%|78.3%|86.7%|85.9%
GPT-6.2 Astra|81.1%|77.0%|83.9%|84.5%
π₁（8B 主干）|71.2%（第 5）|77.6%（第 2）|82.1%（第 3）|83.6%（第 3）
Fable 5.2|76.3%|73.9%|73.7%|76.9%
GPT-6 Astra|75.6%|74.9%|72.9%|80.2%
Fable 5.1|66.1%|69.9%|56.7%|72.8%
Gemini 3.6 Flash|65.0%|64.9%|71.4%|66.3%
Qwen3.6-27B|59.2%|65.2%|52.1%|75.1%
GPT-5.6 Sol|56.6%|62.1%|38.6%|67.9%
Qwen3.5-9B|53.0%|58.6%|37.1%|75.2%"""

TRANSFER = """评测环境与机器人平台|训练是否见过|π₀.₇（%）|π₁（%）|π₁ + Reasoning（%）|平台形态特征
Sim：ARX Bimanual|见过|77|96|94|训练集内双臂基准
Sim：Fanuc CRX-5iA|未见|6|55|65|单臂工业协作臂
Sim：Flexiv Rizon 4|未见|4|65|69|7 自由度自适应臂
Sim：Kinova Gen3|未见|4|63|69|轻型科研协作臂
Sim：Rethink Sawyer|未见|2|68|86|7 自由度单臂
Sim：UFactory Lite 6|未见|1|63|57|桌面级 6 轴轻量臂
Sim：Fanuc CRX-5iA Bimanual|未见|8|66|80|双臂协作配置
Sim：Flexiv Rizon 4 Bimanual|未见|3|44|62|双臂力控配置
Sim：Dexmate Vega-1P|未见|11|59|72|异构几何移动操作器
Sim 未见 8 平台均值|未见|5|60|70|较 π₀.₇ 提升 14×
Real：Dexmate Vega-1P|未见|42|—|94|臂体几何结构迥异于训练集（合笔记本、放耳机）
Real：Fanuc CRX-30iA|未见|20|—|96|明显更重、臂展更长的大型工业臂（放茶盒、叠胶带）
Real 未见 2 平台均值|未见|31|—|95|较 π₀.₇ 提升 +64 pct"""

COMPETITORS = """阵营与代表模型|最新发布时间|核心技术架构与控制频率|载体范围与核心强项|代表性公开基准 / 落地数据|开放度与部署形态
Physical Intelligence — π₁|2026 年 12 月 16 日|动作原生 3 模块 MoT（8B Qwen3 + 从零定制 ViT + Flow Matching 生成专家 + 价值专家），多频异步 + 滚动缓存|跨本体软件大脑（双臂、移动操作器、工业臂），长程语义与灵巧操作结合|6m53s 50% 进度时域，未见真机跨本体 95%，20 个 Pi API 去重展示项|闭源权重，主打云端 Pi API（候补表单正调研本地部署需求）
Google DeepMind — Gemini Robotics 2.5 & ER 2|2026 年 11 月 10 日|双层架构 · ER 2（Gemini Flash 衍生物理推理与工具调用）+ GR 2.5 端到端全身 VLA + ASIMOV-Agentic 安全监督层|覆盖“从脚到指尖”全身控制（双臂 Franka、Apptronik Apollo 2 人形）|200+ 任务较 GR 2 成功率提升 30%–100%、提速 20%–30%，梅赛德斯-奔驰产线配料 96% 成功率|闭源企业级方案，深度绑定 Google Cloud 与 MuJoCo 仿真管线
Figure AI — Helix 02 / Helix 2.5|Helix 2.5 · 2026 年 9 月 17 日|3 级分层全身架构 · S2（7–9 Hz） VLM + S1（~200 Hz） 视觉运动策略 + S0（1 kHz） 神经全身平衡控制（取代 C++ 运动学）|软硬一体专用人形（Figure 03），像素到全身 loco-manipulation|基于全球人类行为数据 Index 预训练，30 个未见湾区家庭零样本完整任务成功率 9% → 56%，适配数据减半|完全闭源，全栈运行在机载嵌入式 GPU 上，零云端延迟依赖
NVIDIA — Isaac GR00T N1.6 & GR00T-Dreams|2026 年 1 月|Cosmos-Reason-2B（解冻顶层 4 层、支持原生宽高比）+ 32 层 DiT 流匹配动作头 + 相对状态动作块，配合 DreamGen 合成神经轨迹（arXiv:2505.12705）|跨桌面双臂（YAM / Agibot）到人形（Unitree G1）的开源工业底座|N1.5→N1.6 全面升级长时域双臂与跨本体泛化，深度打通 Isaac Sim|开放权重（nvidia/GR00T-N1.6-3B），可评估本地部署
Skild AI — Skild Brain (& S1)|2025–2026|原生全形态分层策略（高维低频规划 + 低维高频视觉本体力矩控制），S1 支持单视频上下文零样本模仿|四足、人形、工业臂、低成本硬件（4,000–15,000 美元平台）|抗 1.5× 自重负载、卡轮/断肢自适应，进入富士康 Blackwell 产线及 ABB/UR/MiR 试点|闭源商业模型，参数与学术基准均未公开
开源学术与初创 VLA 代表|2025–2026|OpenVLA-OFT（arXiv:2502.19645，LIBERO 97.1%），RDT-2（arXiv:2602.03310，7B Qwen2.5-VL + UMI），Wall-OSS-0.5（arXiv:2605.30877，梯度桥接协同训练），DreamZero（arXiv:2602.15922，14B 视频扩散 WAM，~7 Hz）|面向学术复现与私有化本地微调|未见同协议的 5 分钟以上杂乱真机连续操作对照|代码与权重按项目核查"""

TITLE='Physical Intelligence π₁（pi1）深度调研与架构全景精解'
PI='https://www.pi.website'
NEWS='https://economictimes.indiatimes.com/tech/artificial-intelligence/physical-intelligence-launches-new-model-after-raising-1-5-billion-in-new-round/articleshow/136809369.cms'
def table(data,high=(),style=''):
    head,*rows=[r.split('|') for r in data.strip().splitlines()]
    assert all(len(r)==len(head) for r in rows),head
    s=f'<div class="gridtable {style}"><table><thead><tr>'+''.join(f'<th scope="col">{escape(h)}</th>' for h in head)+'</tr></thead><tbody>'
    for i,r in enumerate(rows):
        s+='<tr class="key">' if i in high else '<tr>'
        for j,val in enumerate(r):
            tag='td' if j else 'th scope="row"'
            s+=f'<{tag} data-label="{escape(head[j])}">{escape(val)}</{tag[:2]}>'
        s+='</tr>'
    return s+'</tbody></table></div>'

def fold(title,content,cl=''):
    return f'<details class="{cl}"><summary>{title}</summary><div class="inside">{content}</div></details>'

def heading(i,title,summary):
    return f'<header class="chapter"><span>0{i}</span><div><h2>{title}</h2><p>{summary}</p></div></header>'

def chart():
    s=['<svg viewBox="0 0 500 266" role="img" aria-label="物理任务时域从 π₀ 的 7 秒增长到 π₁ 的 413 秒，纵轴为对数刻度">']
    def cy(v):return 225-42*math.log(v/5)
    for v,unit in [(10,'10 秒'),(30,'30 秒'),(60,'1 分'),(180,'3 分'),(420,'7 分')]:
        y=cy(v)
        s.append(f'<path d="M57 {y}H477" stroke="#d5e0ee" stroke-dasharray="3 5"/><text x="45" y="{y+5}" text-anchor="end" fill="#61758f" font-size="13">{unit}</text>')
    pts=[(72+i*65,cy(v)) for i,v in enumerate([7,8,24,39,71,130,413])]
    d='M'+'L'.join(f'{x} {y}' for x,y in pts)
    s.append(f'<defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="#5454cb" stop-opacity=".23"/><stop offset="1" stop-color="#5454cb" stop-opacity=".01"/></linearGradient></defs><path d="{d}V225H72Z" fill="url(#wash)"/><path d="{d}" fill="none" stroke="#5046b9" stroke-width="3.5" stroke-linejoin="round"/>')
    for i,((x,y),label,v) in enumerate(zip(pts,['π₀','π₀.₅','π₀.₆','π₀.₇','dev1','dev2','π₁'],[7,8,24,39,71,130,413])):
        color='#007969' if i==6 else '#5046b9'
        s.append(f'<g text-anchor="middle" font-weight="600"><circle cx="{x}" cy="{y}" r="6.5" stroke="white" stroke-width="2.5" fill="{color}"/><text x="{x}" y="{y-13}" font-size="15" fill="{color}">{v}s</text><text x="{x}" y="251" font-size="15" fill="#263854">{label}</text></g>')
    return ''.join(s)+'</svg>'

def intro():
    return f'''<header class="hero wrap" id="top">
    <div><div class="eyebrow"><i></i> ROBOT LEARNING　/　模型研究　 ·　2026-12-16 发布</div>
    <h1><span>Physical Intelligence <em>π₁</em><small>（pi1）</small></span>深度调研与架构全景精解</h1>
    <p>机器人如何一边记住长任务的进度，一边调整下一次抓握？从 600 小时实机评测出发，沿一条指令追到每一层缓存和每一步控制。</p>
    <div class="chips"><span>动作原生多模态预训练</span><span>Qwen3-8B + 定制 ViT-g/16 + 不对称三专家 MoT</span><span>本地离线可用 · GitHub Pages 兼容</span></div></div>
    <div class="plot"><div class="spread"><b>Physical Task Horizon</b><small>50% 任务进度 · 对数轴</small></div>{chart()}<div class="spread"><span><strong>6m 53s</strong>　时域 · 10.6×</span><span><strong>95%</strong>　未见真机零样本进度</span></div></div></header>
    <nav id="toc"><div class="wrap"><a class="mark" href="#top"><i></i> π₁ <small> RESEARCH</small></a><button id="menu" aria-expanded="false" aria-controls="links">章节目录　☰</button><div id="links">
    <a href="#research">01 调研全景与评测基准</a><a href="#diagrams">02 五张高清原理图解</a><a href="#qa">03 核心技术深度问答（8 讲）</a><a href="#sources">04 信息缺口与一手信源</a></div></div></nav>'''

TIMELINE="""时间|里程碑|训练或产品演进|与本次评测的关系
2024.10|π₀|在视觉语言模型上接入流匹配动作专家，连续生成一段动作。|时域 7 秒
2025.01|FAST|用频域变换压缩动作序列，再把动作编码为离散符号。|动作分词方法，未单列时域
2025.04|π₀.₅|多来源数据协同训练，面向陌生家庭环境的开放世界泛化。|8 秒
2025.11|π*₀.₆ / RECAP|混合人类演示、自主试错与人工纠偏。独立价值模型产生二值优势标签。|官方对照表标作 π₀.₆，24 秒
2026.04|π₀.₇|用质量、速度等元数据和视觉子目标引导技能组合，探索跨本体迁移。|39 秒
2026.10.13|Pi API Beta|开放托管微调和推理网关测试，让团队按现场失败案例补采数据。|产品节点，早于 π₁ 发布
2026.12.16|π₁|动作原生预训练，联合视频预测、分层推理和价值估计。|413 秒，较 π₀.₇ 为 10.59×"""

def evaluation():
    tabs=['A　时域与吞吐','B　长短程消融','C　VLM 排名','D　跨本体迁移']
    panels=[
    '<h4>11 组模型与变体</h4><p>每小时成功数衡量吞吐，平均进度衡量完成了多少步骤。时域列以熟练人类的操作时间计量。破折号表示该组在这张图中没有对应读数。</p>'+table(HORIZON,[10],'metrics')+'''
    <p>413 ÷ 39 ≈ 10.59，413 ÷ 8 ≈ 51.6。这个量级接近整理工作台的 7 分钟，离洗烘、折叠到归柜约 1 小时仍有距离。PI 在同一任务集上测得 Astra 和 Fable 的回合耗时约为 π₁ 的 5 倍。该差异会影响吞吐量，时域拟合使用人类遥操作时长。</p>
    <h4>四个时长区间内，训练中出现过语义相似指令的比例</h4>
    <div class="quartiles">'''+''.join(f'<div><span>{x}</span><b>{v}%</b><div><i style="width:{v}%"></i></div></div>' for x,v in [('8–30 秒',49),('30–60 秒',21),('1–2.5 分钟',3),('2.5–32 分钟',0)])+'''</div><p>这是事后语义相似性检查。最长一组未发现相似提示，已有抓取和摆放技能仍可复用。陌生场景、陌生物体和陌生指令是三种不同的泛化要求。</p>''',
    '<h4>保持动作训练配方，分别移除组件</h4><p>主干对照使用同规模现成 Qwen3-VL。表内差值为消融减完整版，pct 表示百分点。此处按长短程分组，不与 A 表的全任务均值混算。</p>'+table(ABLATIONS,[0,3],'metrics')+'''
    <p><b>长程对主干最敏感。</b>完整模型时域为换主干版本的 4.4×、无推理版本的 1.9×。若改用消融组作分母，长程吞吐增益分别约为 188% 和 51%。</p>
    <p><b>短程排序取决于指标。</b>按进度损失，主干 10.2 ＞ 视频 7.2 ＞ 推理 5.1 ＞ RL 4.2 个百分点。按吞吐损失，主干 13.5 ＞ 推理 8.2 ＞ 视频 5.9 ＞ RL 5.1 次/小时。将长程优先、再看短程补益，可概括为主干、推理、视频、优势条件。长程缺少单独去掉视频或 RL 的结果，无法把四项当作可相加的独立贡献。</p>''',
    '<h4>10 个模型，四种能力切片</h4><p>每项数值是该类基准的均分，排名限于表中模型。具身子类与公开总集有重合，不能将四列再次平均。</p>'+table(VLM,[2],'metrics')+'''
    <p>π₁ 的公开总分低于 Gemini 4 Carbon 10.9 个百分点。规划高于 GPT-6.2 Astra 0.6 个百分点，指向与定位高于 Fable 5.2 8.4 个百分点。任务规划排第 2，指向与定位、空间理解均排第 3。这些是整模成绩，不能单独归功于知识隔离。</p>
    <details><summary>三项具身能力分别包含哪些基准？</summary><div class="inside">
    <p><b>任务规划 · 5 项</b>　EgoPlan-2、RoboInter、RoboProcess、FineBench、RoboFAC-Detect。</p>
    <p><b>指向与定位 · 9 项</b>　VABench-Point、Where2Place、PartAfford、PIO、RefSpatial、RoboRefIt、PointBench、CrossPoint、CrossPoint-Grounding。</p>
    <p><b>空间理解 · 5 项</b>　RoboSpatial、VSI、SAT、CV-Bench、EmbSpatial。</p></div></details>''',
    '<h4>10 个未见平台，另附一个训练内参照</h4><p>按评测环境分为 8 个仿真和 2 个真机条目。Dexmate 同时出现在两个环境。数值均为任务进度，保留官网显示的整数均值。</p>'+table(TRANSFER,[9,12],'metrics')+'''
    <p>仿真未见平台均值从 5% 到 60%，加推理达到 70%。UFactory Lite 6 由 63% 降至 57%，表明额外推理并非处处获益。两台真机的进度从平均 31% 提高到 95%，增加 64 个百分点。真机未给出单独的无推理列。合笔记本、放耳机或叠胶带的结果不能外推成半小时烹饪的完整成功率。</p>''']
    controls=''.join(f'<button role="tab" aria-controls="panel{i}" id="tab{i}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}">{label}</button>' for i,label in enumerate(tabs))
    return '<div class="tabs" role="tablist" aria-label="评测表格">'+controls+'</div>'+''.join(f'<div role="tabpanel" id="panel{i}" aria-labelledby="tab{i}"'+(' hidden' if i else '')+'>'+p+'</div>' for i,p in enumerate(panels))

def research():
    return '<section id="research" class="wrap">'+heading(1,'π₁ 深度调研全景与实测基准','从训练配方到真实部署，先分清任务进度、完整成功和吞吐量。')+f'''
    <div class="highlights">
    <article><small>01　训练范式</small><h3>动作进入预训练</h3><p>从 Qwen3 纯语言模型起步，让定制视觉编码器从头学习图文、视频与机器人动作之间的联系。碰触、滑动、形变都能提供监督。</p></article>
    <article><small>02　物理任务时域</small><h3>39 秒 → 6 分 53 秒</h3><p>在平均进度达到 50% 的交点，π₁ 能应对的人类工作量约为 π₀.₇ 的 10.6 倍。全任务平均进度为 80.90%，吞吐量为 30.57 次成功/小时。</p></article>
    <article><small>03　商业化</small><h3>206 亿美元估值</h3><p><a href="{NEWS}">路透社报道</a>新一轮融资超过 15 亿美元。从 openpi 开放权重到 Pi API 托管服务，π₁ 的权重和私有化方案仍待公开。</p></article>
    </div>
    <h3>为什么让动作参与表征学习？</h3>
    <p>看懂一只柠檬，与判断夹爪能否在它滚动前夹稳，需要不同的证据。互联网图文提供物体语义，视频展示变化，真实机器人轨迹把变化和控制联系起来。π₁ 从语言权重初始化，把机器人动作纳入联合预训练，让主干在预测文字时也学习接触、空间与操作顺序。视觉训练还引入深度、表面法线与分割等密集目标。</p>
    <p>理解主干写入各层 KV，生成专家把上下文转为连续控制，价值专家在线估计动作好坏。三个模块有独立参数，同时复用上下文。<a href="#fig1">图 01</a> 展示完整信息流。</p>
    {fold('三大模块的输入、权重与监督目标',table(MODULES))}
    <h3>从 π₀ 到 π₁ 的七个节点</h3>{table(TIMELINE,[6])}
    <p>这条路线还与两组研究相交。Transfusion 联合离散与连续生成，Meta MoT、BAGEL 及 BagelVLA 探索参数拆分和多模态交互。VPP、UVA、WorldVLA 与 DreamZero 则研究预测未来如何帮助动作学习。π₁ 把视频预测、分层语言记忆和价值学习放到同一套动作原生预训练流程里。<a href="#sources">查阅相关论文</a></p>
    <h3 id="benchmarks">如何读懂 600 小时的实机评测</h3>
    <p>PI 在训练未见的杂乱场景里使用新采购的物体，以 300 多条程序生成的指令运行超过 10,000 个回合，任务包括清理油漆、收拾柜台、包装电池、折餐巾和挂毛衣。研究者让熟练操作员用同一机器人完成任务，以所需时间衡量难度，再按模型完成的子步骤比例打分。</p>
    <div class="callout"><b>6 分 53 秒究竟量的是什么？</b>把平均任务进度拟合为人类操作时长的函数，取曲线穿过 50% 的位置。它既不代表机器人每次能连续运行的时长，也不保证半数回合完整成功。该设计借鉴了 <a href="https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/">METR 时间跨度评测</a>。</div>
    {evaluation()}
    <p class="fine">数据来自 <a href="{PI}/blog/pi1">PI 发布页与图表</a>、<a href="{PI}/download/pi1.pdf">技术报告</a>。保留调研记录从图表取得的精度，包括吞吐量与进度的小数位。原始逐回合日志和独立复现实验未纳入本页。</p>
    '''+deployment()+'</section>'

def deployment():
    demos="""评测条件|场景|任务链
目标环境适应|咖啡与订单|按萃取表现调整研磨度，按电商订单拣选、配套和打包（Kitting）。
目标环境适应|XT60F 工业线束|演示包含测量和裁切 4 英寸 18 AWG 红黑线，以及剥线、焊接和区分极性。
补充技能，陌生家庭|烤蔬菜|西葫芦、茄子去蒂并切 1 英寸块，切柠檬收刀、开蘑菇盒。加油盐胡椒，调料瓶放回木托盘，拌匀铺盘、挤半颗柠檬、送入烤箱关门。
补充技能，陌生家庭|按规则归位生鲜|饮料进冰箱、清洁剂入水槽下柜、酱料留餐桌。纸品放洗碗机左侧顶层抽屉，柠檬和西葫芦留在案板旁，其他水果进灶台右侧果篮，罐头放微波炉左上柜，关好门和抽屉。
补充技能，陌生家庭|衣物与随身物品|短裤、牛仔裤和 T 恤折好分三层收纳，椅上杂物放洗衣篮，床上的 AirPods 和茶几上的墨镜归置床头柜。"""
    clients="""自助测试|工作内容|披露的试验条件或结果
Almond|双臂机器人为自身零件去毛刺|迭代 4 天
Chef Robotics|双臂装配汉堡|33 条演示，隔夜微调
General Instinct|服务器装配|3 天，使用开源基线约 5% 的微调数据
Omakase Robotics|D1 人形倒茶|97 条演示，10/10 次成功。报告跨机迁移无需逐机标定相机
Foundry|发动机装配|约 500 条演示，隔夜训练
Deft|汽车工厂轮式人形|6 天内成功率达到基线的 2 倍以上
Intuition.dev|训练及部署|5 小时内完成
Hackathon|45 名开发者，含迷你挖掘机|约 1 小时，3 路相机和手柄信号，无关节角本体信息
Ultra|仓库打包|精简至约 12 小时数据后，难以灵活地用语言提示引导策略"""
    return f'''
    {fold('实机演示的适应条件与完整任务链', '<p>PI 为这些工作流补采了技能数据。家庭测试使用未见住宅、物品和新提示，未剪辑演示最长约 30 分钟。单次展示与统计时域分开解读。</p>'+table(demos))}
    <h3>2026 年底的四条技术与商业路线</h3>
    <p>从交付对象看，可分为跨本体策略服务（PI、Skild）、推理与全身控制平台（Google）、软硬一体人形（Figure）、开放工业底座与学术模型（NVIDIA 等）。下表保留调研时的版本和公开指标。各方的任务、硬件、数据和成功定义均有差别。</p>
    {table(COMPETITORS,style='rivals')}
    <p class="fine">横向资料包括厂商自报和行业报道。硬件试点、分层频率、参数细节及开放范围按所列版本理解，未逐条独立复测。尤其需要区分产线成功率、家庭完整任务成功率和 PI 的步骤进度。<a href="#sources">对照原始发布</a></p>
    <h3>从开放权重到托管微调</h3>
    <p>据 <a href="{NEWS}">Reuters 报道</a>，Avenir 与 Lux Capital 领投了这一轮。公开资料给出的估值轨迹约为 2025 年底 56 亿、2026 年中 115 亿、12 月 206 亿美元，累计融资约 35 亿美元。早期投资方包括 Bezos Expeditions、OpenAI、Thrive Capital 与 CapitalG。融资和估值不能替代营收或已付费部署数据。</p>
    <p><a href="https://github.com/Physical-Intelligence/openpi">openpi</a> 提供 π₀、π₀-FAST、π₀.₅ 等早期资源。<a href="{PI}/blog/api-beta">Pi API Beta</a> 把数据上传、托管微调、推理网关与实机失败回采连在一起。<a href="{PI}/waitlist">候补表单</a>列有遥操作、UMI、第一人称视频和仿真数据，也询问云端、本地或两者兼用的需求。这些选项尚不足以证明已提供本地权重或边缘容器。</p>
    <h4>首批 6 个合作案例与自助 Beta 的 14 个新增展示项</h4>
    <p>首批覆盖 Actor（犹他州无人装载机）、AgRobotics（加州三指夹爪采草莓）、CloudChef（商用厨房）、奶牛场合作方（无人推料拖拉机）、Ultra（布鲁克林仓储打包）与 Weave（旧金山家庭、酒店、洗衣店叠衣）。</p>
    <p>官网自助区列出 15 项，Ultra 与首批重合，去重后共 <b>20 个展示项</b>。其中含一次 Hackathon 活动及匿名合作方，不能据此确认有 20 家独立付费客户。Beta 早于 π₁ 发布，案例也不能全部归为 π₁ 测试。</p>
    {table(clients)}
    <p class="fine">其余展示方包括 Argon Robotics、Dream Machines、Formic Robotics、Frontier Machines、robot.com 和 Yondu。样本量与任务难度各异，10 次试验全成功不能说明长期可靠性。</p>
    <div class="duo"><article><h4>官方说明的五项限制</h4><ol><li>执行任意用户指令仍有差距。</li><li>跨本体零样本成绩集中在短操作，复杂任务稳定性待提高。</li><li>训练数据难以完全排除语义相似的短指令。</li><li>动作原生配方仍处于早期验证，扩大规模的效果待检验。</li><li>日本、瑞士、美国等地的云端试点暴露出现场网络挑战。</li></ol></article>
    <article><h4>部署前还要追问什么？</h4><ol><li>50% 进度阈值与 99.9% 以上完整交付率之间有多远？早期偏差如何累积？</li><li>外部通用模型的适配、超时与底层控制接口是否可公平复核？</li><li>遇到断网、私有数据限制和供应商迁移，谁能接管？</li><li>发布初期的讨论以转述为主，能否取得独立实验、长程失败案例与原始记录？</li></ol></article></div>'''

GUIDES=[
['左侧同时输入多视角观测、目标、运行状态和条件。图像、文字、推理与离散动作都进入理解主干。','沿蓝线看主干如何写入上下文。两个独立专家只读取可用 KV，剪刀表示训练时阻断反向梯度。','绿色分支给出连续动作。训练还预测未来视频，橙色分支估计 V/Q 并反馈优势。推理可跳过后两项。'],
['当前帧与历史五帧经 ViT-g/16 切块，NaViT 风格打包允许不同分辨率。','目标、计划、记忆、质量、速度和优势作为条件。图中以 Qwen3 分词和词嵌入查表示意，具体编码待确认。','离散动作如 −17、142 提供自回归监督。即使专家梯度被截断，主干仍能从动作学习。','连续动作加噪并投影，流时间经自适应 RMSNorm 调制。','冻结视频 VAE 编码未来帧，采用单独噪声调度学习接触与形变。+4 秒是展示时点。'],
['先看左侧六槽位，t+1 秒到来时移除 t−5 秒。长期状态由计划和记忆文本延续。','右侧按行读取。①–③ 不依赖专家，④–⑥ 只能读允许的主干位置，不能借缓存读到未来标签。','④ 看不到 ⑤，⑤ 可以看 ④。这一非对称性让部署跳过视频去噪。其余格子为区块示意，价值查询另需防泄露。'],
['蓝线是前向读取，红虚线在 KV 处截断。绿色表示图文、推理和离散动作等主干监督。','论文示例中任务推理每 1–2 秒一次，运动推理约每 250 毫秒一次。模型按情境决定推理量，可用 DFlash 草稿头做推测解码。','1 Hz 描述视觉记忆更新。动作分支异步读取最新可用状态，控制频率未据此确定。5× 是官网单回合时长对照。'],
['先看顶栏。4096、36 层和 151,936 词表来自初始化基座。专家维度、动作步数与价值分桶数按符号保留。','从左至右比较视觉、文本和 KV。等长时 S_vis = 6 × N_cam × N_v，分辨率不同时按每幅图实际长度求和。','生成专家训练处理 T + S_vid 个位置，部署保留 T 个。视频和价值输出在训练期提供监督。悬停具体符号读定义，移到框内空白处读转换。']]

def diagrams():
    s='<section class="wrap wide" id="diagrams">'+heading(2,'五张高清原理图解','从信息流读到张量维度。点击图片放大，或打开独立 HTML 查看可编辑的内嵌 SVG。')
    for i,name in enumerate(names):
        preview=f'<a href="{name}.png"><img alt="{titles[i]}" width="3200" height="1920" src="{name}.png"></a>'
        if i==4:
            preview=f'''<div class="spread" id="modes"><div role="group" aria-label="图 05 显示模式">
            <button id="live" aria-pressed="true">交互模式（悬停查变量）</button><button id="still" aria-pressed="false">静态 PNG</button></div>
            <a href="{name}.html" target="_blank" rel="noopener">新标签页全屏交互 ↗</a></div>
            <iframe id="tensor" title="{titles[i]}" src="{name}.html"></iframe>
            <div id="fallback" hidden>{preview}</div>'''
        guide=''.join(f'<li>{escape(a)}</li>' for a in GUIDES[i])
        s+=f'''<article class="diagram" id="fig{i+1}"><div class="spread"><h3><small>0{i+1}</small>　{titles[i]}</h3><span><a href="{name}.html">独立 HTML / SVG</a>　<a href="{name}.png">查看大图</a>　<a href="{name}.png" download>下载 PNG ↓</a></span></div>
        <figure>{preview}<figcaption><strong>怎么读这张图</strong><ol>{guide}</ol></figcaption></figure></article>'''
    glossary='<p>点击变量固定弹窗，按 Esc 或点击空白解除。小屏可用右上角速查抽屉，或在下表离线查阅。</p>'
    for i,title in enumerate(LANES):
        records=[]
        for row in TERMS.splitlines():
            group,kind,key,label,value,body,note=row.split('|')
            if int(group)==i:
                records.append('|'.join([key,label,value,body+note]))
        glossary+=f'<h4>{title} · {len(records)} 项</h4>'+table('符号|含义|取值或公式|训练与推理说明\n'+'\n'.join(records),style='gloss')
    glossary+='<div class="formula">36 × 2 × 8 × 128 × 2 字节 = 147,456 字节 = 144 KiB/Token<br>M_KV = 144 KiB × B × S_ctx</div><p>按基座配置与 BF16 存储估算，只计主干键值。模型权重、专家缓存、中间激活、分页和内存分配另计。</p>'
    return s+fold('全量变量分组速查表　·　52 项与 BF16 显存公式',glossary,'dictionary')+'</section>'

def lesson(i,title,lead,body):
    return f'<details class="lesson" id="lesson{i}"><summary><small>第 {i} 讲</small><span>{title}</span></summary><div class="inside"><p class="lead">{lead}</p>{body}<a href="#qa" class="back">返回八讲目录 ↑</a></div></details>'

def lessons():
    s='<section class="wrap" id="qa">'+heading(3,'核心技术深度问答（8 讲）','沿着同一个控制问题，区分模型训练、单步推理与真实机器人执行。')+'''
    <div class="spread"><p class="fine">36 层算例沿用 Qwen3-8B 配置。未公布的接口、分桶与掩码均按教学示例说明。</p><button id="expand" aria-expanded="false">全部展开</button></div>'''
    s+=lesson(1,'1 Hz 滚动视觉 KV 缓存淘汰的是什么？','t+1 秒到来时，各层移除 t−5 秒对应的整组视觉 K 和 V。全局前缀不随这次替换清空。','''
    <p>一帧指同一采样时刻的所有相机。假设每台相机产生 N_v 个 Token，当新观测写入时，每层 K 与 V 各释放 N_cam × N_v 个位置。实现可以复用缓冲区，逻辑驱逐也不要求显存分配器立刻归还物理页。</p>'''+table('''时点|从最早到最新的六个观测时刻|发生的操作
t|t−5、t−4、t−3、t−2、t−1、t|当前帧和过去五帧，首尾相距五秒
t+1|t−4、t−3、t−2、t−1、t、t+1|旧 t−5 出队，新 t+1 入队''')+'''
    <h4>为什么五秒记忆能服务几十分钟的任务？</h4>
    <p>短期视觉能回答“柠檬刚才朝哪边滚、夹爪是否滑开”。跨数十分钟的任务还要记住“柠檬已归位、下一步收黄瓜”。后者通过 <code>&lt;plan&gt;</code> 与 <code>&lt;memory&gt;</code> 更新任务进度和物体状态，无需保存全程图像。</p>
    <p><b>全回合可见</b>的是 GOAL、METADATA 和 ADVANTAGE 等条件。计划与记忆也不参加视觉队列的淘汰，但内容会改写，旧文本的 KV 可能需要重建。不能把逻辑上的长期记忆等同于某一份物理 KV 永久不变。</p>
    <div class="formula">S_vis = 6 × N_cam × N_v　　ΔS_vis = −N_cam × N_v + N_cam × N_v = 0</div>
    <p>若每个时点共 100 个视觉位置，窗口就是 600 个位置，按基座 BF16 估算每个样本约 84.375 MiB。固定视角、分辨率、文本预算与输出块长后，单步成本不再随已执行分钟数增长。<a href="#fig3">对照图 03</a></p>''')
    s+=lesson(2,'π₁ 三专家不对称 MoT 与 Meta 原版 MoT 差在哪？','先看参数按什么拆，再看谁能读取谁，最后单独检查梯度能否穿过读取边界。','''
    <p>把模型想成三栋 36 层大楼，主楼和两栋副楼之间设 36 座同层空中连廊。每一层的主楼交出一份上下文，副楼可以读取，主楼无需等待副楼的输出。这里把每层的一组接口比作一座连廊。只有基座的 36 层有配置依据，专家的实际层数、连接密度和对齐投影都未据此确定。</p>'''+table('''维度|Meta MoT · arXiv:2411.04996|π₁ 功能拆分
分工|按文本、图像或语音分配平级参数|理解主干统一处理多模态，另有生成、价值两套权重
注意力|全序列共享自注意力，任务掩码允许时模态可双向交互|专家读取主干 KV，主干不等待专家。生成分支内视频看动作，动作不看未来视频
梯度|共享注意力允许跨模态梯度沿有效路径回传|知识隔离在共享 KV 处停止专家损失回传
生命周期|按输入模态调度参数，掩码随训练目标变化|部署关闭价值估计与视频去噪，动作专家继续工作
节拍|参数拆分本身不规定在线调度|任务、运动、视觉历史与动作块按不同频率异步更新''')+'''
    <p>“对称”概括参数地位。原版全局注意力也要服从因果约束，自回归位置不能读未来符号。π₁ 的不对称还体现在优化方向。</p>
    <div class="formula">C = KV_backbone(x)　　u = Expert(stopgrad(C), z)<br>∂L_expert / ∂θ_backbone = 0　（经该接口）</div>
    <p>前向时 stopgrad(C) 的数值和 C 相同，反向时这条路径的导数为零。主干仍从图文、推理文本和离散动作目标中学习。这样可降低连续去噪梯度干扰语义表征的风险。<a href="#fig4">沿图 04 的红线回看</a></p>''')
    s+=lesson(3,'32 × 128 为什么等于 4096？8 个 KV 头够用吗？','把 32 个查询头想成 32 位观察员，每人用 128 个分量提问。每四位观察员共享一份索引和内容，但问题与注意力权重各自独立。','''
    <p>输入向量先乘学习得到的投影矩阵。每个头都能读取原输入的所有 4096 维，随后把投影结果重排为多头张量。这里的等式来自该基座配置，不要求所有 Transformer 都满足。</p>
    <div class="formula">D_vlm = H_q × d_h = 32 × 128 = 4096<br>[B,S,4096] → [B,32,S,128] → [B,S,4096]</div>'''+table('''运算|形状|每个位置在做什么
XW_Q|[B,S,4096] → [B,32,S,128]|生成 32 个问题
XW_K 与 XW_V|各 [B,S,1024] → [B,8,S,128]|生成 8 组键值供查询头共享
QKᵀ / √128 + M|[B,32,S_new,S_ctx]|第 i 个查询头读取第 floor(i/4) 组键，头编号从 0 开始
softmax 分数乘 V|[B,32,S_new,128]|每个头对值做独立的加权和
转置、拼接、W_O|[B,S_new,4096]|整合 32 个观察结果再写回残差流''')+'''
    <p>训练中对完整序列做自注意力时可取 S_new = S_ctx = S。逐词推理时 S_new = 1。GQA 的四倍共享压缩的是 K/V 的存储和读带宽，32 个查询头仍分别计算注意力。</p>
    <div class="formula">标准多头 MHA　36 × 2 × 32 × 128 × 2 B = 576 KiB/Token<br>分组查询 GQA　36 × 2 × 8 × 128 × 2 B = 144 KiB/Token</div>
    <p>同精度、层数和序列长度下，KV 变为原来的 1/4，节省 75%。例如 B=1、S_ctx=1550，主干 KV 从约 871.9 MiB 降到 218.0 MiB。这一比例不适用于整机总显存。</p>''')
    s+=lesson(4,'L = 36 时，层间传什么？哪一层过 LM Head？','沿深度传的是新位置的隐藏状态。K、V 在各自层内沿时间复用，也可作为各层对专家的横向接口。','''
    <p>可以把 36 个解码器块看作串联的特征加工过程。从视觉端的边缘和几何，到物体与文字绑定、相对位置，再到规划意图，是一种理解深度的直觉。这里没有逐层探针证据把这些功能固定分配给具体楼层。</p>
    <h4>跟踪第 ℓ 层的一次增量前向</h4>
    <div class="formula">x = RMSNorm(h_{ℓ−1})<br>Q_ℓ, K_new, V_new = Proj_ℓ(x)<br>C_ℓ ← append(C_ℓ, K_new, V_new)<br>u = h_{ℓ−1} + Attention_ℓ(Q_ℓ, C_ℓ, mask)<br>h_ℓ = u + MLP_ℓ(RMSNorm(u))</div>
    <p>略去旋转位置编码、Q/K 归一化等细节。两次加法都是残差更新。第 ℓ+1 层收到 <code>h_ℓ [B,S_new,4096]</code> 后，用自己的权重重新投影。第 ℓ 层的 K/V 不作为下一层的输入，它们留在这一层，等下一次查询读取。若专家逐层对齐，主干可提供 36 级不同深度的上下文接口。</p>
    <div class="formula">h₃₆ → Final RMSNorm → LM Head (4096 → 151,936) → logits</div>
    <p>常规主干词表预测只用最后一层输出。训练时可对监督位置并行算损失，普通单步生成只取最后一个有效位置，得到 [B,1,151936]。采样结束，若无调试、推测解码或其他消费者，临时隐藏状态和 logits 就可释放。历史 Token、位置信息和各层 KV 仍需保留。视觉更新仅需写缓存时，无需为每个视觉位置算词表。</p>''')
    s+=lesson5()+lesson6()+lesson7()+lesson8()
    return s+'</section>'

def lesson5():
    return lesson(5,'泳道 2 全解 · 自回归、因果掩码和增量视觉帧','S_out 出现在训练输入里，是因为模型可以一次看到整条带标签的样本。右移对齐和因果掩码共同保证它不能偷看下一词。','''
    <h4>同一个样本的两种执行顺序</h4>
    <p>取 S_pre=50、S_vis=1500、S_out=4。令 x 表示 1550 个条件位置，y₁…y₄ 表示四个目标。图 05 的拼接长度为 1554。Teacher Forcing 把真实历史喂给模型，用位置 1550 的输出预测 y₁，用 1551、1552、1553 的输出依次预测 y₂、y₃、y₄（从 1 编号）。最后一个目标位置可预测结束符或忽略。</p>'''+table('''阶段|本次输入|可见长度|新预测
训练整序列|x 和 y₁…y₄|1554 个位置，按位置遮挡|选取对齐的 4 个位置并行算损失
推理 Prefill|x|1550|末位生成 y₁
Decode 1|y₁|1551|生成 y₂
Decode 2|y₂|1552|生成 y₃
Decode 3|y₃|1553|生成 y₄
可选追加|y₄|1554|写入最后一个符号，供后续推理或专家读取''')+'''
    <p>所以“采样了四个词”与“缓存已追加四个位置”之间可以差一次前向。若目标是让专家也读到 y₄，必须确保它的状态已经写入。</p>
    <h4>4 × 4 因果掩码的数值例子</h4>
    <p>只取文本区块，行是 Query，列是 Key。令未遮挡的分数都为 0。加性掩码 M 在 j ≤ i 时取 0，在 j &gt; i 时取 −∞。每格显示加掩码后的分数及其 softmax 权重。</p>
    <div class="formula">P = softmax(QKᵀ / √d_h + M)　　exp(−∞) = 0　　Y = PV</div>'''+table('''Q / K|1|2|3|4
1|0 → 1|−∞ → 0|−∞ → 0|−∞ → 0
2|0 → ½|0 → ½|−∞ → 0|−∞ → 0
3|0 → ⅓|0 → ⅓|0 → ⅓|−∞ → 0
4|0 → ¼|0 → ¼|0 → ¼|0 → ¼''',style='matrix')+'''
    <p>以下五行 PyTorch 针对方形自注意力，假设 GQA 头已经按组匹配。增量解码需要按绝对位置偏移构造可见区间，不能直接沿用无偏移的左上角三角形。</p>
    <pre><code>scores = (q @ k.transpose(-2, -1)) / q.size(-1)**0.5
blocked = torch.ones_like(scores, dtype=torch.bool).triu(1)
scores = scores.masked_fill(blocked, float("-inf"))
weights = scores.softmax(dim=-1)
out = weights @ v</code></pre>
    <p>上面先算完整分数再屏蔽，主要用于教学。因果 FlashAttention 可以跳过整个严格上三角块。长度 S 时，可见配对数为 S(S+1)/2，长序列相对全矩阵接近节省 50% 的注意力配对计算。对角块、投影、MLP 和访存仍有成本，不能据此推断整模提速两倍。</p>
    <h4>新词和新图像怎样共用缓存？</h4>
    <p>每个头每步只算底部 <code>1 × S_ctx</code> 的分数行。权重用来汇聚 V 后即可释放，融合内核甚至无需把完整行写回显存。历史缓存只追加 K/V，不存历史注意力矩阵。固定头数和头宽时，单步注意力为 O(S)，从头生成 S 步的总量仍可达 O(S²)。</p>'''+table('''对比|新来一个词|新来一帧共 100 个视觉 Token
进入主干前|查词嵌入|ViT 编码、投影，对齐为 100 个向量
本次隐藏状态|[B,1,4096]|[B,100,4096]
可见范围|允许的历史和自身|先驱逐最旧帧，再读前缀、余下五帧与新帧自身
逐层注意力|1 × S_ctx|100 × S_ctx，帧内双向仅作工程示意
输出|词表头预测下一词|各层更新 KV，纯观测写入可跳过 LM Head''')+'''
    <p>此处另取每帧 100 个位置，所以六帧共 600 个，和前文 1500 的例子分开。相同点在于都用新位置做查询，复用历史键值。它们的来源、可见性和输出头不同。若旧文本依赖已变更的前缀，还需评估失效与重算范围。</p>''')

SCENES=[
('对齐原料','视觉与语言编码','多视角图像经 ViT 投影。指令“把柠檬放案板旁”经分词与查表。用相同宽度表示各位置，保留位置与视角信息。','图像 + 指令 → [1, S_pre + S_vis, 4096]'),
('建立缓存','36 层 Prefill','逐层传递隐藏状态，各层留下自己的键和值。画面里夹爪和柠檬的关系进入缓存，最后一个有效位置预测第一段推理。','K_ℓ, V_ℓ → 各 [1, 8, S_ctx, 128]'),
('逐词推理','自回归 Decode','先定位案板和柠檬，再决定如何接近。每段新文本写入上下文。下列四段是语义示意，实际分词边界可不同。','<think>　降低　右夹爪　抓握'),
('生成动作','MoT 专家读取 KV','训练架构在主楼旁接入生成和价值两栋独立副楼。此刻是部署，只有生成专家工作。它从噪声开始，按最新 KV 同时更新 T 个动作位置，跳过视频与价值分支。','[1, T, d] 噪声 → v_a → ODE → a′ [1, T, d]'),
('观察结果','1 Hz 滚动更新','柠檬已经移到案板旁。下一次采样替换最旧视觉槽，计划把已完成项划掉。若柠檬滚偏，后续推理可以改写抓取方案。','[t−5, …, t] → [t−4, …, t+1]')]
def lesson6():
    buttons=''.join(f'<button data-step="{i}" aria-pressed="{str(i==0).lower()}">{i+1}　{a}</button>' for i,(a,*_) in enumerate(SCENES))
    acts=''.join(f'<div class="act"'+(' hidden' if i else '')+f'><h4>第 {i+1} 幕　{b}</h4><p>{c}</p><div class="formula">{escape(d)}</div></div>' for i,(a,b,c,d) in enumerate(SCENES))
    return lesson(6,'把柠檬放案板旁 · 从标准 VLM 到 MoT 的五幕推演','前三幕可以按标准自回归 VLM 理解。第四幕首次需要另一套权重读取主干的分层 KV，生成连续控制。第五幕再把环境变化送回主干。',f'''
    <div id="story" data-scene="0"><div class="steps">{buttons}</div>
    <div class="theater"><svg viewBox="0 0 420 260" role="img" aria-label="机械夹爪把柠檬从左侧移到案板旁，下方显示最近六次观测">
    <rect width="420" height="260" rx="16" fill="#eef3fc"/>
    <path d="M24 24H396M24 165H396" stroke="#a6b8d2" stroke-width="3"/>
    <rect x="265" y="125" width="124" height="39" rx="9" fill="#edc78e" stroke="#b77936"/>
    <text x="327" y="150" text-anchor="middle" fill="#75460b">案板</text>
    <g id="grip"><rect x="94" y="16" width="64" height="15" rx="5" fill="#334373"/>
    <g id="hand"><rect x="121" y="-54" width="10" height="116" fill="#647caa"/>
    <rect x="92" y="54" width="68" height="23" rx="6" fill="#5046b9"/>
    <path id="finger1" d="M101 73L86 91V109" stroke="#36426e" fill="none" stroke-width="7" stroke-linecap="round"/>
    <path id="finger2" d="M151 73L166 91V109" stroke="#36426e" fill="none" stroke-width="7" stroke-linecap="round"/></g></g>
    <g id="fruit"><path d="M96 147Q100 127 125 127Q150 126 156 145Q149 165 126 164Q102 164 96 147Z" fill="#ffdb58" stroke="#cc871c" stroke-width="2"/>
    <path d="M121 125Q124 111 142 116Q139 127 121 125" fill="#208366"/></g>
    <g id="frames">{''.join(f'<rect x="{25+62*i}" y="188" width="58" height="44" rx="7" fill="#d9e2fa"/><text x="{54+62*i}" y="216" text-anchor="middle" fill="#304da9" font-size="15"></text>' for i in range(6))}</g></svg>
    <div aria-live="polite">{acts}</div></div><div class="spread"><button id="play">播放五幕</button><small>可点选任意一幕 · 教学示意，时间不按真实频率缩放</small></div></div>
    <h4>并行到底发生在哪里？</h4><p>第三幕有严格的生成次序，后一词依赖前一词。第四幕中，一次流匹配前向同时处理整块 T 个位置，但不同 ODE 积分步依次执行。机器人还要按控制节拍消费动作，不能把并行预测理解为同时执行所有动作。</p>
    <div class="formula">示例路径　a_τ = (1−τ) ε + τ a　　v* = a − ε<br>欧拉一步　a_(τ+Δτ) ≈ a_τ + Δτ · v_θ(a_τ, τ, KV)</div>
    <p>以上选用噪声到数据的时间方向。图中的 36 座连廊描述分层读取的直觉。模块在系统启动时已经存在，四条泳道可交叠执行，无需每个动作都从第一幕重新开始。</p>''')

def lesson7():
    return lesson(7,'V(s) 与 Q(s, a) 如何训练？从三条轨迹算到优势分位数','V 问“现在通常能做得怎样”，Q 问“如果先执行这块动作，之后通常能做得怎样”。两者应在相同参考策略、奖励和时间尺度下比较。','''
    <h4>从分布到期望</h4>
    <p>状态 s 包含当前能看到的观测与任务上下文。设回报桶中心为 zᵢ，两个分布头分别输出 K_bins 个分数，经 softmax 得到 pᵢ 与 uᵢ。每个样本各有一组分布，期望才是标量价值。</p>
    <div class="formula">V(s) = Σᵢ pᵢ zᵢ　　Q(s,a) = Σᵢ uᵢ zᵢ<br>A(s,a) = Q(s,a) − V(s)</div>
    <p>例如只剩三种回报 −10、−5、0，若状态分布为 (0.4, 0.4, 0.2)，则 V = −6。采取某动作后的分布为 (0.1, 0.5, 0.4)，那么 Q = −3.5，优势为 +2.5。相同均值也可能来自完全不同的失败风险，保留分布能表达这一区别。</p>
    <h4>把柠檬放案板旁 · 从结果标签算经验回报</h4>
    <p><a href="https://arxiv.org/html/2511.14759v1">π*₀.₆ 的 RECAP</a> 用回合成功标签构造稀疏终点反馈，加上每步时间成本。令 E 为终点索引，避免与动作块步数 T 混淆。以下采用无折扣回报。</p>
    <div class="formula">rₜ = 0　　　　　t = E 且成功<br>rₜ = −C_fail　　 t = E 且失败<br>rₜ = −1　　　　 t &lt; E<br>Gₜ = Σⱼ₌ₜᴱ rⱼ</div>
    <p>下表的“5 步”指 5 个付出 −1 的非终点动作，随后单列终点奖励。为使桶号可手算，设 C_fail = 20，桶号 0…200，中心 zᵢ = −23 + 0.1i。RECAP 论文使用 201 桶，这里的范围、步数、惩罚和参考分布均为教学设定。π₁ 的 K_bins 仍是未知量。</p>
    <div class="formula">i = clip(round((G + 23) × 10), 0, 200)</div>'''+table('''轨迹与结果|累计奖励 GT|从 0 编号的桶|示例优势 A|参考分位数
A · 5 步干脆成功|5 × (−1) + 0 = −5|(−5 + 23) × 10 = 180（第 180 桶）|−5 − (−7.2) = +2.2|18/20 = p90
C · 10 步反复调整后成功|10 × (−1) + 0 = −10|(−10 + 23) × 10 = 130（第 130 桶）|−10 − (−7.2) = −2.8|7/20 = p35
B · 3 步后碰翻失败|3 × (−1) − 20 = −23|(−23 + 23) × 10 = 0（第 0 桶）|−23 − (−7.2) = −15.8|1/20 = p05''')+'''
    <p><b>桶号如何变成 p90？</b>再设同一状态有 20 个等权参考动作，回报为 −23、−10、−5、−3 的动作分别有 1、6、11、2 个。取确定性续行，令每个动作的 Q 等于该例回报，V = (−23 −60 −55 −6)/20 = −7.2。用“小于或等于当前 Q 的占比”计算经验分位数，A 获得 (1+6+11)/20 = 0.90。C 是 7/20，B 是 1/20。换参考分布就会换分位数，不能直接拿桶号除以 200。</p>
    <h4>从 Monte Carlo 回报到分布式时序差分学习</h4>
    <p>真实随机环境中，一次轨迹的 GT 是经验回报样本，不能当作精确的 Q。若 30 分钟任务最后一步偶然失手，把整段结果直接归给开头每一次抓取，学习信号会很嘈杂。π₁ 同时学习 V 和 Q 的回报分布，并用 Distributional TD-Learning 更新。</p>
    <div class="formula">非终点的一步目标示意　Z_target = rₜ + γ Z_ref(sₜ₊₁)<br>终点目标　Z_target = rₜ</div>
    <p>把下一状态的分布按奖励平移、按折扣缩放，再投回当前支持集。这样能利用较近的状态估计，减少完整回合蒙特卡洛回报的方差，但也会引入自举偏差。多步长度、目标网络与投影细节需要实际实现确认。</p>
    <h4>怎样在一次前向中防止标签泄露？</h4>
    <p>下面给出一种工程排布。Q 评估数据里真实执行的干净动作块 a，和生成专家使用的加噪 a_τ 分开。V 必须只依赖状态，两个头都应隔离当前 ADVANTAGE、未来结果以及携带这些内容的隐藏状态。</p>
    <div class="formula">[&lt;V_query&gt;, a₁, …, a_T, &lt;Q_query&gt;]　＋　只含可用历史的主干 KV</div>'''+table('''Query 行|干净状态 KV|V_query|真实动作块|Q_query|当前优势与未来结果
V_query|可读|自身|屏蔽|屏蔽|屏蔽
动作位置|可读|屏蔽|块内可见|屏蔽|屏蔽
Q_query|可读|可读|整块可读|自身|屏蔽''',style='matrix')+'''
    <p>每层都要检查间接路径。如果主干状态早已注意到优势标签，最后只遮住标签列仍会泄露。可先生成不含优势的共享前缀，再追加策略条件，或保留独立的状态视图。Stop-Gradient 只阻断反向传播，不能消除前向泄露。图 03 中的区块可见性须结合这层约束阅读，具体序列与掩码未获官方逐项确认。</p>''')

def lesson8():
    return lesson(8,'ADVANTAGE 和 METADATA 都能选快慢，为什么还要两个？','quality / speed 描述整条示范的属性，q 衡量当前状态下某一动作块相对参考动作的优劣。整段高质量示范里也会有一次多余的试探。','''
    <p>π*₀.₆ 的 RECAP（RL with Experience and Corrections via Advantage-conditioned Policies）将价值估计转成二值条件，如 <code>Advantage: positive</code> 或 <code>Advantage: negative</code>。它能利用自主轨迹和人工纠偏。π₁ 在同一主干旁训练价值专家，在线产生更细的连续优势分位数。</p>
    <div class="formula">q ∈ [0, 1]　　q → 1 选择接近最优的行为　　q = 0 回到标准行为克隆（BC）</div>
    <p>这里的端点语义来自 π₁ 论文 §3.4。q=0 表示不提高对最优程度的要求，并非强迫机器人选最差动作。p90 也不等于 90% 的任务成功概率。</p>'''+table('''比较维度|METADATA|ADVANTAGE
粒度|整回合或轨迹级，宏观属性通常保持稳定|状态与动作块级，随局部选择变化
来源|数据附带的示范质量、速度等标记|价值专家从 V 与 Q 的分布估计动作相对质量
问题|希望模仿哪类执行风格？|眼下这一步相对同状态其他选择表现如何？
数值例子|quality 5/5，speed 4/5|干脆抓取 p90，犹豫调整 p35，碰翻 p05
训练用途|组织异质示范，保留不同速度与品质的条件|利用次优轨迹，区分有价值的步骤和失误
部署用途|按任务指定希望的属性|可选择高分位目标，省去在线价值专家
限制|全局标签难以定位一次失手|依赖价值估计和参考策略，分布外可能失准''')+'''
    <p>在“快速放柠檬”的示范中，抓稳后移到案板旁可能得高 q，接近玻璃杯时减速也可能得高 q。速度条件描述整体偏好，价值比较取决于眼下状态。二者能同时进入策略条件。</p>
    <p>图 02 把条件排在前缀区域。工程上可以把分位数写成 p90 这样的文本 Token，也可以把标量映射为条件向量。两者都传递条件，但量化精度、平滑性和参数化并不相同。π₁ 使用哪种底层编码、条件位置及采样规则，仍待公开实现确认。</p>''')

def references():
    gaps=[
     ('模型规格','已知 Qwen3-8B 初始化、ViT-g/16 和可变分辨率打包。ViT 的实际层数、输入范围与参数量，冻结 VAE 型号，生成与价值专家规模、连接方式、总参数量、流匹配步数、动作分词是否沿用 FAST 和词表扩展仍待确认。'),
     ('数据与算力','遥操作总小时数、第一人称视频与互联网数据配比、仿真占比、集群规模、总 FLOPs 与训练成本未获核实。'),
     ('部署与延迟','1 Hz 为视觉记忆节奏。控制频率、T、云端往返延迟、推理精度、单机显存和离线回退方案仍需实测。'),
     ('长程单因素消融','官网长程面板未分别给出移除 RL 和视频训练的数值。短程增益不能直接外推。'),
     ('开放与商业交付','计价单位、私有化或边缘交付时间、π₁ 权重计划，以及 openpi 是否补充 π₀.₆、π₀.₇ 尚待官方说明。'),
     ('证据覆盖与独立复核','本次读到论文公开索引中的相关章节和图表，未逐页复核全部 PDF 与附录。未掌握内部实现和逐回合数据。分桶、时序掩码、专家层间连接与文本更新策略中的推导请按示例阅读。')]
    papers=[('RECAP','2511.14759'),('Transfusion','2408.11039'),('Meta MoT','2411.04996'),('VPP','2412.14803'),('UVA','2503.00200'),('BAGEL','2505.14683'),('WorldVLA','2506.21539'),('DreamZero','2602.15922'),('OpenVLA-OFT','2502.19645'),('RDT-2','2602.03310'),('Wall-OSS-0.5','2605.30877'),('GR00T-Dreams','2505.12705'),('FlashAttention-2','2307.08691')]
    refs=[
    ('Physical Intelligence',[(n,PI+url) for n,url in [('π₁ 发布与评测','/blog/pi1'),('π₁ 技术报告 · PDF','/download/pi1.pdf'),('Pi API Beta','/blog/api-beta'),('部署需求表','/waitlist'),('π₀','/blog/pi0'),('FAST','/research/fast'),('π₀.₅','/blog/pi05'),('π*₀.₆','/blog/pistar06'),('π₀.₇','/blog/pi07')]]+[('openpi','https://github.com/Physical-Intelligence/openpi')]),
    ('模型配置与评测方法',[('Qwen3-8B · config.json','https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json'),('METR · Time Horizon','https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/')]),
    ('相关论文',[(n+' · '+v,'https://arxiv.org/abs/'+v) for n,v in papers]),
    ('厂商发布与模型卡',[('DeepMind · Gemini Robotics 2.5','https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/'),('Figure · Helix 2.5','https://www.figure.ai/news/helix-2-5-zero-shot-30-home-generalization'),('NVIDIA · GR00T N1.6','https://huggingface.co/nvidia/GR00T-N1.6-3B'),('Skild · S1','https://skild.ai/blogs/s1')]),
    ('融资报道 · 媒体来源',[('Reuters · The Economic Times 转载',NEWS),('The Next Web · 融资与模型发布','https://thenextweb.com/news/physical-intelligence-1-5bn-20-6bn-valuation-pi1'),('Silicon Report · 累计融资','https://www.siliconreport.com/physical-intelligence-raises-1-5b-siliconangle-reports')])]
    body=''.join(f'<li><b>{a}</b><p>{b}</p></li>' for a,b in gaps)
    links=''.join(f'<h4>{name}</h4><div class="links">'+''.join(f'<a href="{url}" rel="noopener" target="_blank">{label} ↗</a>' for label,url in rows)+'</div>' for name,rows in refs)
    return '<section class="wrap" id="sources">'+heading(4,'信息缺口与一手信源','资料截至 2026-12-17，整理于 2026-12-18。以下六类问题仍需公开信息或独立验证。')+f'<ol class="gaps">{body}</ol><h3>阅读原始资料</h3><p>本文及图解可离线阅读。只有点击以下外部资料链接时才需要联网。</p>{links}</section>'

STYLE="""
:root{--ink:#14253e;--sub:#50627b;--blue:#304da9;--violet:#5046b9;--teal:#007969;--rule:#dbe4f0;--paper:#f6f9fc;--bar:66px}
*{box-sizing:border-box}html{scroll-padding-top:calc(var(--bar) + 16px)}body{margin:0;color:var(--ink);background:linear-gradient(180deg,#edf3ff 0,#f7f9fd 570px,#fff 1200px);font:17px/1.82 FONT;overflow-wrap:anywhere;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
[hidden]{display:none!important}*::selection{background:#dae5ff}h1,h2,h3,h4,p,figure,ol,pre{margin:0}a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}button,summary{cursor:pointer;color:inherit;font:inherit}
button{border:1px solid var(--rule);border-radius:10px;background:white;font-size:15px;font-weight:600;padding:8px 16px;color:var(--blue)}button:hover{background:#edf1ff}button[aria-pressed=true],button[aria-selected=true],#play{background:var(--blue);color:white;border-color:var(--blue)}
:focus-visible{outline:3px solid #859af5;outline-offset:3px}
.wrap{width:min(90%,1130px);margin-inline:auto}.wide,.hero,#toc>.wrap{width:min(92%,1340px)}
.spread,.chips,.links,#links,.mark,.eyebrow,.tabs,.steps,#modes>div{display:flex;flex-wrap:wrap;align-items:center;gap:10px}.spread{justify-content:space-between}
p{color:#354967;margin:12px 0 18px;max-width:94ch}b,strong{color:var(--ink)}small,.fine{font-size:14px;color:var(--sub)}h2,h3,h4{line-height:1.42;text-wrap:pretty}
h2{font-size:clamp(25px,2.7vw,38px);letter-spacing:-.04em}h3{font-size:clamp(22px,2vw,28px);margin:46px 0 16px}h4{font-size:20px;margin:28px 0 12px}ol{padding-left:1.5em}li{margin:.45em 0}li::marker{color:var(--blue);font-weight:650}
.hero{display:grid;grid-template-columns:1.27fr 1fr;align-items:center;gap:5%;padding:64px 0 56px}
.hero>*{min-width:0}.eyebrow,.mark{color:var(--blue);font-size:14px;font-weight:650;letter-spacing:.06em}
.eyebrow i,.mark i{display:inline-block;transform:skew(-22deg);width:5px;height:20px;background:var(--violet);box-shadow:9px 0 var(--blue),18px 0 var(--teal);margin:0 21px 0 4px;border-radius:2px}
h1{font-size:clamp(29px,3.46vw,51px);line-height:1.29;margin:23px 0 17px;letter-spacing:-.05em}h1 span{display:block;letter-spacing:-.037em}h1 em{font-style:normal;color:var(--violet)}h1 small{font-size:.55em;letter-spacing:0;font-weight:550}
.hero p{font-size:18px;max-width:35em}.chips{gap:8px}.chips span{border:1px solid #d8e2f2;border-radius:7px;color:#41567d;background:#ffffffa8;padding:4px 9px;font-size:13px;font-weight:550}
.plot{border-radius:21px;background:#ffffffdc;padding:21px 25px 18px;box-shadow:0 9px 36px #213a600d;border:1px solid #d7e0f1}
.plot svg,.theater svg{display:block;width:100%;margin:10px 0}.plot .spread:last-child{border-top:1px solid var(--rule);padding-top:12px;color:var(--sub);font-size:14px;gap:6px}.plot strong{font:650 22px/1.4 -apple-system,sans-serif;color:var(--teal)}
#toc{position:sticky;top:0;z-index:9;background:#fffffff5;backdrop-filter:blur(14px);border-block:1px solid var(--rule)}
#toc>.wrap{display:flex;align-items:center;justify-content:space-between;min-height:var(--bar)}.mark{font-size:23px;gap:7px}.mark small{font-size:12px;color:var(--blue)}#menu{display:none}#links a{padding:7px 12px;color:var(--sub);font-weight:600;font-size:15px;border-radius:8px}
#links a[aria-current],#links a:hover{background:#eef2ff;color:var(--blue);text-decoration:none}
main>section{padding:58px 0 36px}.chapter{display:flex;gap:20px;align-items:flex-start;border-bottom:1px solid var(--rule);padding-bottom:22px;margin-bottom:24px}
.chapter>span{flex:none;white-space:nowrap;font:600 clamp(32px,4vw,55px)/1.1 Menlo,monospace;color:var(--violet);letter-spacing:-.07em}.chapter p{margin:6px 0 0;font-size:16px}
.highlights,.duo,.gaps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.highlights article,.duo article,.gaps li{border:1px solid var(--rule);border-radius:15px;background:white;padding:20px 22px}
.highlights article{border-top:3px solid var(--violet)}.highlights article:nth-child(2){border-top-color:var(--teal)}.highlights article:nth-child(3){border-top-color:#cf7d23}
.highlights h3,.duo h4{margin:7px 0 10px;font-size:23px}.highlights p,.duo li,.gaps p{font-size:16px;margin:7px 0}.duo,.gaps{grid-template-columns:repeat(2,minmax(0,1fr));margin:28px 0}.duo article{background:var(--paper)}
.gaps{list-style:none;padding:0;counter-reset:number}.gaps li{counter-increment:number;margin:0}.gaps li:before{content:'0' counter(number);font:600 15px Menlo,monospace;color:var(--violet);margin-right:16px}
.gridtable{margin:20px 0;border:1px solid var(--rule);border-radius:13px;overflow:hidden;background:white}
table{border-collapse:collapse;width:100%;text-align:left;font-size:15px;line-height:1.62;color:#283d59}th,td{padding:13px 15px;border-bottom:1px solid #e5ebf3;vertical-align:top}thead th{background:#edf3fb;color:#3b5173}
tbody tr:last-child>*{border:0}tbody tr:nth-child(even){background:#f9fbfe}tbody tr.key{background:#e4f7f3;color:#005f55;font-weight:650}tbody tr:hover{background:#f0efff}
.metrics th,.metrics td{text-align:right}.metrics tr>*:first-child,.metrics tr>*:last-child{text-align:left}
.rivals table{font-size:14px;table-layout:fixed}.rivals tr>*:nth-child(2){width:11%}.rivals tr>*:nth-child(3){width:25%}.rivals th,.rivals td{padding:13px 10px}
.gloss tr>*:last-child{width:47%}.gloss tbody th,.matrix td,code,.formula,pre{font-family:"SF Mono",Menlo,Consolas,monospace}
.matrix table{table-layout:fixed;text-align:center}.matrix td,.matrix th{padding:10px 5px}.matrix tbody th{color:var(--blue)}
.callout,.formula,.lead{background:#eef3ff;border-left:4px solid var(--blue);padding:16px 22px;border-radius:0 12px 12px 0;margin:20px 0;color:#293e65}
.callout b{display:block;color:var(--blue);margin-bottom:6px}.tabs{display:grid;grid-template-columns:repeat(4,1fr);margin:28px 0 14px;gap:7px}.tabs button{padding:10px 6px}
.quartiles{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:22px 0;font-size:15px}
.quartiles b{float:right;color:var(--violet)}.quartiles div div{margin-top:10px;height:7px;background:#e8eef7;border-radius:6px}.quartiles i{display:block;height:100%;background:var(--violet);border-radius:6px}
.diagram{margin:40px 0 72px}.diagram h3{font-size:clamp(18px,1.6vw,22px);margin:0}.diagram h3 small{color:var(--violet);font-size:18px}
.diagram .spread{font-size:15px}.diagram a{font-weight:600}
figure{margin-top:16px;border-radius:17px;box-shadow:0 8px 32px #213a600b;border:1px solid var(--rule);overflow:hidden;background:white}
figure img,#tensor{display:block;width:100%;height:auto;aspect-ratio:5/3;border:0}
figcaption{padding:20px 26px;border-top:1px solid var(--rule);font-size:16px;color:#3b5173}figcaption ol{margin-top:6px}
#modes{padding:12px 20px;border-bottom:1px solid var(--rule)}
details{border:1px solid var(--rule);border-radius:14px;background:white;margin:12px 0}details[open]{box-shadow:0 6px 24px #213a6009}
summary{display:flex;align-items:center;list-style:none;padding:18px 24px;gap:20px;line-height:1.55;font-weight:620;color:var(--ink)}
summary::-webkit-details-marker{display:none}summary:after{content:'+';font-size:25px;line-height:1;color:var(--blue);margin-left:auto}
details[open]>summary:after{content:'−'}summary:hover{color:var(--blue)}
.inside{padding:0 26px 22px;display:flow-root}.lesson summary{font-size:19px}.lesson small{flex:none;color:var(--violet)}
.lesson .inside{max-width:970px;margin:auto}.lead{background:#e7f7f3;border-color:var(--teal);color:#12564e;font-weight:600}
.formula{font-size:16px;line-height:1.8}.back{font-size:14px}code{font-size:.9em;color:#344aa0}pre{background:#182b49;padding:20px;border-radius:12px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65}pre code{color:#e0edff}
.steps{display:grid;grid-template-columns:repeat(5,1fr)}.steps button{font-size:14px;padding:8px 3px}
.theater{display:grid;grid-template-columns:40% minmax(0,1fr);gap:24px;align-items:center;margin:14px 0}.act h4,.act .formula{margin:5px 0}.act p{font-size:16px}
#grip,#hand,#fruit,#finger1,#finger2,#frames rect{transition:transform .6s,fill .5s}
[data-scene="1"] #hand{transform:translateY(10px)}[data-scene="2"] #hand{transform:translateY(37px)}
[data-scene="3"] #grip,[data-scene="4"] #grip{transform:translateX(90px)}
[data-scene="3"] #hand{transform:translateY(36px)}[data-scene="3"] #finger1{transform:translateX(10px)}[data-scene="3"] #finger2{transform:translateX(-10px)}
[data-scene="3"] #fruit,[data-scene="4"] #fruit{transform:translateX(90px)}
[data-scene="3"] #fruit{animation:carry 1.65s both}[data-scene="3"] #grip{animation:carry 1.65s both}
@keyframes carry{0%,22%{transform:translate(0,0)}40%{transform:translate(0,-27px)}76%{transform:translate(90px,-27px)}100%{transform:translate(90px,0)}}
[data-scene="4"] #frames rect:nth-last-of-type(1){fill:#8edccc}
.links a{padding:7px 12px;background:var(--paper);border-radius:8px;border:1px solid var(--rule);font-size:15px}footer{padding:26px 0 56px;color:var(--sub);border-top:1px solid var(--rule);font-size:14px}
[data-scene="2"] .act .formula span{animation:revealWord .32s both}
@keyframes revealWord{from{opacity:0}to{opacity:1}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media(max-width:1070px){.highlights h3{font-size:19px}#links{gap:2px}#links a{font-size:14px;padding:8px}.mark small{display:none}.plot{padding:15px}.hero{gap:3%}.rivals table{font-size:13px}}
@media(max-width:900px){
:root{--bar:56px}.hero{grid-template-columns:1fr;gap:26px;padding:32px 0}.plot{max-width:610px;width:100%;margin:auto}
#menu{display:block;padding:5px 12px}#links{display:none;position:absolute;top:100%;left:0;right:0;background:white;box-shadow:0 12px 20px #183b601a;padding:12px 4%}
#links.open{display:grid}#links a{padding:10px}.mark small{display:inline}
.highlights,.duo,.gaps{grid-template-columns:1fr}.theater{grid-template-columns:minmax(0,1fr);gap:4px}.theater svg{max-width:375px;margin:6px auto}
.gridtable:not(.matrix) :is(table,tbody){display:block}.gridtable:not(.matrix) thead{display:none}
.gridtable:not(.matrix) tr{display:block;padding:9px 12px;border-bottom:1px solid var(--rule)}
.gridtable:not(.matrix) tr>*{border:0;text-align:left;width:100%;padding:4px 0}
.gridtable:not(.matrix) tbody th{display:block;font-size:16px;color:var(--blue)}
.gridtable:not(.matrix) td{display:grid;grid-template-columns:34% minmax(0,1fr);gap:8px;font-size:14px}
.gridtable:not(.matrix) td:before{content:attr(data-label);font-size:13px;color:var(--sub)}
.quartiles,.tabs{grid-template-columns:repeat(2,1fr)}.steps{grid-template-columns:repeat(3,1fr)}
}
@media(max-width:600px){body{font-size:16px}.wrap,.wide,.hero,#toc>.wrap{width:92%}h1{font-size:7.55vw;margin-top:15px}.hero p{font-size:16px}.eyebrow{font-size:11px;letter-spacing:0}.chips span{font-size:12px}.plot{padding:12px}.plot strong{font-size:16px}.plot .spread:last-child,.plot small{font-size:11px}.plot b{font-size:14px}
main>section{padding:34px 0 12px}.chapter{gap:10px}.chapter>span{font-size:24px}.chapter h2{font-size:22px}.chapter p{font-size:14px}
h3{margin-top:32px}.inside,figcaption{padding:12px}.diagram{margin:28px 0 44px}.diagram .spread{font-size:13px}#modes{padding:8px}#modes>div{gap:4px}
button{font-size:14px;padding:7px 10px}summary,.lesson summary{font-size:16px;padding:15px 12px;gap:8px}
.lesson small{font-size:12px}.matrix td,.matrix th{font-size:12px;padding:8px 2px}.formula,pre,.callout,.lead{font-size:14px;padding:13px}
.steps button{font-size:12px}.tabs button{font-size:14px}.quartiles{font-size:13px}}
@media print{#toc,#modes,#tensor,#expand,#play,.back{display:none!important}#fallback[hidden],[role=tabpanel][hidden],.act[hidden]{display:block!important}.diagram{break-before:page}tr{break-inside:avoid}body{background:white}}
""".replace('FONT',F)
SCRIPT="""
const $=id=>document.getElementById(id), all=sel=>[...document.querySelectorAll(sel)];
function menu(open){$('links').classList.toggle('open',open);$('menu').setAttribute('aria-expanded',open)}
$('menu').onclick=()=>menu(!$('links').classList.contains('open'));
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))menu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)});
function track(){
 const active=all('main>section').filter(s=>s.getBoundingClientRect().top<150).pop();
 all('#links a').forEach(a=>{if(active && a.hash==='#'+active.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})
}
window.addEventListener('scroll',track,{passive:true});track();
const tabs=all('[role=tab]');
function tab(index){
 tabs.forEach((b,i)=>{b.tabIndex=i===index?0:-1;b.setAttribute('aria-selected',i===index);$('panel'+i).hidden=i!==index});
}
tabs.forEach((b,i)=>{
 b.onclick=()=>tab(i);
 b.onkeydown=e=>{
  const n={ArrowRight:(i+1)%4,ArrowLeft:(i+3)%4,Home:0,End:3}[e.key];
  if(n!==undefined){e.preventDefault();tab(n);tabs[n].focus()}
 }
});
const qa=all('.lesson');
const words=document.querySelectorAll('.act')[2].querySelector('.formula');
const tokens=words.textContent.split('　');
words.replaceChildren(...tokens.map((word,i)=>{
 const part=document.createElement('span');part.textContent=word+' ';part.style.animationDelay=(.58*i)+'s';return part;
}));
function expandState(){
 const expanded=qa.every(d=>d.open);
 $('expand').textContent=expanded?'全部收起':'全部展开';
 $('expand').setAttribute('aria-expanded',expanded)
}
$('expand').onclick=()=>{const open=!qa.every(d=>d.open);qa.forEach(d=>d.open=open);expandState()};
qa.forEach(d=>d.addEventListener('toggle',expandState));
function reveal(){
 const id=location.hash.slice(1),target=$(id);
 if(target?.matches('.lesson')){target.open=true;target.scrollIntoView()}
 if(target?.matches('[role=tabpanel]')){tab(+id.slice(-1));$('benchmarks').scrollIntoView()}
}
reveal();window.addEventListener('hashchange',reveal);
let step=0,timer;
function display(i){
 step=i;$('story').dataset.scene=i;
 all('.act').forEach((a,j)=>a.hidden=j!==i);
 all('[data-step]').forEach((a,j)=>a.setAttribute('aria-pressed',j===i));
 all('#frames text').forEach((n,j)=>{let v=j-5+(i===4?1:0);n.textContent=v===0?'t':v>0?'t+1':'t'+v})
}
function stop(){clearInterval(timer);timer=null;$('play').textContent=step===4?'重新播放':'播放五幕'}
all('[data-step]').forEach((b,i)=>b.onclick=()=>{display(i);stop()});
$('play').onclick=()=>{
 if(timer){stop();return}
 if(step===4)display(0);
 $('play').textContent='暂停';
 timer=setInterval(()=>{display(step+1);if(step===4)stop()},4200)
};
$('lesson6').addEventListener('toggle',()=>{if(!$('lesson6').open)stop()});display(0);
let printClosed=[];
window.addEventListener('beforeprint',()=>{printClosed=all('details:not([open])');printClosed.forEach(d=>d.open=true)});
window.addEventListener('afterprint',()=>printClosed.forEach(d=>d.open=false));
const frame=document.getElementById('tensor'), png=document.getElementById('fallback');
function syncFrame(){
  if(frame.hidden)return;
  const b=frame.getBoundingClientRect();
  if(b.bottom<=0 || b.top>=innerHeight)return;
  frame.contentWindow.postMessage({type:'tensor-view',top:Math.max(0,$('toc').getBoundingClientRect().bottom-b.top),end:Math.min(b.height,innerHeight-b.top)},'*');
}
function setInteractive(live){
  frame.hidden=!live;png.hidden=live;
  document.getElementById('live').setAttribute('aria-pressed',String(live));
  document.getElementById('still').setAttribute('aria-pressed',String(!live));
  syncFrame();
}
document.addEventListener('pointerdown',()=>{
  if(!frame.hidden)frame.contentWindow.postMessage({type:'tensor-dismiss'},'*');
});
document.getElementById('live').onclick=()=>setInteractive(true);
document.getElementById('still').onclick=()=>setInteractive(false);
window.addEventListener('scroll',syncFrame,{passive:true});
window.addEventListener('resize',syncFrame);
window.addEventListener('message',e=>{if(e.source===frame.contentWindow&&e.data?.type==='tensor-ready')syncFrame()});
frame.addEventListener('load',syncFrame);
syncFrame();
"""
def gallery():
    page=f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title><meta name="description" content="π₁ 实机评测、架构图、可交互张量词典和八讲技术问答。">
<link rel="icon" href="data:,"><style>{STYLE}</style></head>
<body>{intro()}<main>{research()}{diagrams()}{lessons()}{references()}</main>
<footer class="wrap spread"><span>π₁　/　独立技术解读　·　2026.12.18　·　非官方页面</span><a href="#top">回到顶部 ↑</a></footer>
<script>{SCRIPT}</script></body></html>"""
    (ROOT/'index.html').write_text(page,encoding='utf8')

gallery()
if __name__=='__main__':
    for name in names:
        png=ROOT/(name+'.png')
        with tempfile.TemporaryDirectory() as profile:
            sp.run([chrome,'--headless=new','--disable-gpu','--no-first-run','--disable-background-networking',
                '--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows',
                '--deterministic-mode','--disable-gpu-vsync','--disable-frame-rate-limit',
                '--user-data-dir='+profile,'--force-device-scale-factor=2','--window-size=1600,960','--screenshot='+str(png),(ROOT/(name+'.html')).as_uri()+('?static=1' if name==names[4] else '')],check=True,timeout=60)
        assert struct.unpack('>II',png.read_bytes()[16:24])==(3200,1920)
        print(png.name,png.stat().st_size,'bytes')
