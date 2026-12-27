#!/usr/bin/env python3
# 《余烬》六张战场地图工程包程序化量产
# 标准对齐旧三图: 每元素 主图17 + 子件5x11 + 材质PBR(硬链接) + 构建卡/参数卡
# 效果/白膜为程序工程示意渲染, 拓扑/UV为示意非真实网格导出, PBR程序派生非烘焙 —— 均在文档如实标注
import os, sys, math, random, hashlib, csv, json, html
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.expanduser("~/workspace/proactivity/yujin-maps-new3")
OUT = os.path.join(ROOT, "工程包")
W, H = 2048, 1152
FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
_fonts = {}
def F(sz):
    if sz not in _fonts: _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------------- 地图与元素目录 ----------------
# categories: (类型名, 数量, 形体, 尺寸范围(L,W,H), 碰撞)
MAPS = [
 dict(mode="战场争夺", name="01-轨道港货舱区", size=(1200, 900), target=190,
      sky=((16,26,48),(70,110,160)), ground=(52,58,66), accent=(255,140,40),
      zones=[("西登陆坪",150,450),("A货舱群",330,640),("B维修坞",360,260),("C调度塔区",600,450),
             ("D燃料区",840,640),("E东货舱群",870,260),("东登陆坪",1050,450),("磁轨走廊",600,760),("集装箱街区",600,150)],
      cats=[("调度塔",1,"tower",(36,36,86),"盒体(可进)"),("货舱库房",14,"warehouse",(42,26,14),"盒体(可进)"),
            ("集装箱阵列",26,"container",(12,2.4,2.6),"盒体(可上顶)"),("磁轨吊机",6,"crane",(30,10,35),"盒体"),
            ("维修坞棚",10,"warehouse",(30,20,11),"盒体(可进)"),("燃料罐组",12,"tank",(9,9,12),"圆柱"),
            ("登陆坪平台",8,"platform",(40,40,1.2),"盒体(可站)"),("气闸门楼",10,"gate",(14,8,9),"盒体(动态门)"),
            ("掩体工事",30,"cover",(4,1.2,1.1),"盒体"),("反载具路障",16,"barrier",(3,1,1.4),"盒体"),
            ("通讯天线塔",8,"antenna",(4,4,28),"圆柱"),("悬浮货运车",10,"vehicle",(9,3.4,3.2),"盒体(动态)"),
            ("装甲运兵车掩体位",6,"vehicle",(8,3,2.8),"盒体"),("管道桥架",12,"pipe",(24,2,6),"盒体"),
            ("照明灯塔",10,"antenna",(1.2,1.2,14),"圆柱"),("货运升降台",6,"platform",(10,10,4),"盒体(动态)"),
            ("维修机械臂",5,"crane",(8,6,12),"盒体")],
      points=[("部署区","红方西登陆坪",150,450,"装甲运兵车x2/维修车x1"),("部署区","蓝方东登陆坪",1050,450,"装甲运兵车x2/维修车x1"),
              ("据点A","A货舱群",330,640,"占领半径35m"),("据点B","B维修坞",360,260,"占领半径35m"),
              ("据点C","C调度塔",600,450,"核心据点 占领半径40m"),("据点D","D燃料区",840,640,"占领半径35m"),
              ("据点E","E东货舱群",870,260,"占领半径35m"),("载具路线","载具大道(东西横贯)",600,450,"宽18m"),
              ("载具路线","磁轨吊机轨",600,760,"吊机平台可乘 +35m"),("特殊区","低重力甲板",600,90,"跳跃增强")],
      mats=[("深灰装甲钢",(74,82,92),0.55,0.8),("信号橙涂装",(216,98,16),0.5,0.6),("货舱保温板",(168,174,180),0.7,0.2),
            ("锈蚀钢",(90,78,70),0.75,0.7),("深色玻璃",(24,42,58),0.15,0.9),("甲板防滑面",(58,62,68),0.9,0.3),
            ("燃料罐白漆",(210,212,214),0.45,0.4),("橡胶密封",(20,20,22),0.95,0.0),("青色灯带",(0,210,225),0.3,0.1),
            ("混凝土",(150,148,142),0.9,0.0),("集装箱蓝漆",(36,84,140),0.55,0.6),("集装箱绿漆",(44,110,80),0.55,0.6)]),
 dict(mode="战场争夺", name="02-熔核裂谷工厂", size=(1400, 960), target=190,
      sky=((48,26,20),(150,80,50)), ground=(66,52,44), accent=(255,110,30),
      zones=[("西岸台地",180,480),("A冷却塔群",420,700),("B熔炉车间",430,260),("C反应塔区",700,480),
             ("D能源站",980,700),("E钻井台",970,260),("东岸台地",1220,480),("北管道桥",700,760),("南管道桥",700,200),("谷壁栈道",700,480)],
      cats=[("熔核反应塔",1,"tower",(44,44,96),"盒体(可进)"),("冷却塔",8,"tank",(26,26,52),"圆柱"),
            ("熔炉车间",12,"warehouse",(48,30,18),"盒体(可进)"),("管道桥",2,"bridge",(180,10,14),"盒体(可通行)"),
            ("能源站房",12,"warehouse",(30,20,12),"盒体(可进)"),("钻井台架",10,"crane",(16,16,34),"盒体"),
            ("储料罐组",16,"tank",(10,10,14),"圆柱"),("谷壁栈道段",14,"platform",(30,4,2),"盒体(可站)"),
            ("掩体工事",32,"cover",(4,1.2,1.1),"盒体"),("反载具路障",16,"barrier",(3,1,1.4),"盒体"),
            ("输料管道段",18,"pipe",(28,2.4,7),"盒体"),("烟囱塔",8,"antenna",(6,6,44),"圆柱"),
            ("熔岩导流槽",10,"platform",(36,8,1),"无(伤害区)"),("维修车库",8,"warehouse",(26,18,10),"盒体(可进)"),
            ("照明灯塔",10,"antenna",(1.2,1.2,14),"圆柱"),("黑曜石岩体",13,"rock",(12,9,8),"盒体")],
      points=[("部署区","红方西岸台地",180,480,"装甲车x3"),("部署区","蓝方东岸台地",1220,480,"装甲车x3"),
              ("据点A","A冷却塔群",420,700,"占领半径35m"),("据点B","B熔炉车间",430,260,"占领半径35m"),
              ("据点C","C反应塔",700,480,"核心据点 占领半径40m"),("据点D","D能源站",980,700,"占领半径35m"),
              ("据点E","E钻井台",970,260,"占领半径35m"),("载具路线","北管道桥",700,760,"载具唯一通道之一"),
              ("载具路线","南管道桥",700,200,"载具唯一通道之一"),("特殊区","熔岩裂谷",700,480,"伤害区/热浪扭曲")],
      mats=[("耐热黑钢",(52,50,54),0.6,0.8),("熔核橙涂装",(224,96,20),0.5,0.6),("冷却塔混凝土",(156,150,142),0.9,0.0),
            ("锈蚀管道钢",(104,72,52),0.8,0.7),("黑曜石",(30,28,34),0.35,0.2),("耐火砖",(140,84,62),0.95,0.0),
            ("深色玻璃",(30,34,40),0.15,0.9),("警示黄漆",(220,170,30),0.55,0.4),("熔岩自发光",(255,90,10),0.4,0.0),
            ("灰烬地面",(84,76,70),1.0,0.0),("储料罐红漆",(150,44,36),0.55,0.6),("橡胶密封",(20,20,22),0.95,0.0)]),
 dict(mode="战场争夺", name="03-澜渊海港", size=(1200, 900), target=185,
      sky=((20,44,70),(110,170,200)), ground=(60,74,82), accent=(255,150,50),
      zones=[("西平台",150,450),("A集装箱码头",340,650),("B潜艇坞",350,250),("C指挥塔区",600,450),
             ("D吊机群",850,650),("E东码头",860,250),("东平台",1050,450),("北栈桥",600,720),("南航道",600,160)],
      cats=[("指挥塔",1,"tower",(34,34,78),"盒体(可进)"),("码头仓库",14,"warehouse",(44,26,14),"盒体(可进)"),
            ("集装箱阵列",26,"container",(12,2.4,2.6),"盒体(可上顶)"),("港口吊机",8,"crane",(34,12,40),"盒体"),
            ("潜艇坞棚",6,"warehouse",(52,24,16),"盒体(可进)"),("储油罐组",12,"tank",(11,11,13),"圆柱"),
            ("栈桥段",16,"bridge",(40,7,3),"盒体(可通行)"),("停机坪平台",8,"platform",(36,36,1.2),"盒体(可站)"),
            ("掩体工事",30,"cover",(4,1.2,1.1),"盒体"),("反载具路障",14,"barrier",(3,1,1.4),"盒体"),
            ("巡逻艇",8,"vehicle",(14,4.4,4),"盒体(动态)"),("登陆艇",6,"vehicle",(16,5,4.4),"盒体(动态)"),
            ("灯塔信标",6,"antenna",(3,3,26),"圆柱"),("管道桥架",12,"pipe",(24,2,6),"盒体"),
            ("照明灯塔",10,"antenna",(1.2,1.2,14),"圆柱"),("防波堤段",8,"wall",(36,4,5),"盒体")],
      points=[("部署区","红方西平台停机坪",150,450,"装甲车x2/巡逻艇x2"),("部署区","蓝方东平台停机坪",1050,450,"装甲车x2/巡逻艇x2"),
              ("据点A","A集装箱码头",340,650,"占领半径35m"),("据点B","B潜艇坞",350,250,"占领半径35m"),
              ("据点C","C指挥塔",600,450,"核心据点 占领半径40m"),("据点D","D吊机群",850,650,"占领半径35m"),
              ("据点E","E东码头",860,250,"占领半径35m"),("载具路线","北栈桥陆路",600,720,"宽10m"),
              ("载具路线","南航道水路",600,160,"船只通道"),("特殊区","平台间水面",600,450,"可游泳 游速跑速1/3")],
      mats=[("海港钢蓝",(54,78,98),0.55,0.8),("信号橙涂装",(216,98,16),0.5,0.6),("仓库保温板",(170,176,180),0.7,0.2),
            ("锈蚀钢",(96,76,62),0.8,0.7),("深色玻璃",(22,44,62),0.15,0.9),("甲板防滑面",(56,66,72),0.9,0.3),
            ("储油罐白漆",(212,214,216),0.45,0.4),("混凝土堤",(148,150,146),0.9,0.0),("青色灯带",(0,210,225),0.3,0.1),
            ("集装箱红漆",(156,52,44),0.55,0.6),("集装箱蓝漆",(36,84,140),0.55,0.6),("船体深灰",(48,54,60),0.5,0.7)]),
 dict(mode="搜打撤", name="01-沉没都市废墟", size=(1100, 880), target=200,
      sky=((30,44,58),(120,150,165)), ground=(62,68,66), accent=(0,210,225),
      zones=[("西渗透区",120,440),("双子塔区",550,560),("商场区",330,640),("医院区",340,240),
             ("地铁站区",760,300),("东码头",950,440),("积水主街",550,330),("高楼群北",550,740),("公寓群南",550,130)],
      cats=[("双子塔主楼",2,"tower",(38,38,110),"盒体(逐层可进)"),("高层住宅楼",18,"building",(26,20,54),"盒体(逐层可进)"),
            ("商场裙楼",6,"warehouse",(52,36,18),"盒体(可进)"),("医院楼",4,"building",(44,28,36),"盒体(逐层可进)"),
            ("地铁站口",6,"gate",(16,10,7),"盒体(可进)"),("商铺门面",24,"shop",(9,7,4.5),"盒体(可进)"),
            ("积水街道段",14,"platform",(48,14,0.4),"无(涉水减速)"),("天桥段",10,"bridge",(34,4,3),"盒体(可通行)"),
            ("废弃车辆",22,"vehicle",(4.6,1.9,1.6),"盒体"),("集装箱掩体",18,"container",(6,2.4,2.6),"盒体(可上顶)"),
            ("掩体工事",26,"cover",(3.4,1,1.1),"盒体"),("广告牌架",12,"billboard",(8,0.6,10),"盒体"),
            ("码头吊机",4,"crane",(28,10,32),"盒体"),("泵房小楼",10,"building",(14,10,9),"盒体(不可进)"),
            ("路灯杆",14,"antenna",(0.4,0.4,7),"圆柱"),("保险库门",2,"gate",(4,1,4.2),"盒体(动态)"),
            ("直升机停机坪",4,"platform",(24,24,0.6),"盒体(可站)"),("橡皮艇码头",4,"platform",(16,8,1),"盒体(可站)")],
      points=[("渗透点","西渗透点",120,440,"出生"),("渗透点","北渗透点",550,820,"出生"),("渗透点","南渗透点",550,60,"出生"),
              ("渗透点","东渗透点",980,440,"出生"),("高价值搜刮区","双子塔保险库",550,560,"守卫队/保险库门"),
              ("中价值搜刮区","商场",330,640,"巡逻队"),("中价值搜刮区","医院",340,240,"巡逻队"),
              ("中价值搜刮区","地铁站",760,300,"地下通道"),("撤离点","楼顶停机坪(信号弹条件)",550,560,"条件撤离"),
              ("撤离点","西橡皮艇(常开慢)",80,440,"常开"),("撤离点","东直升机(限时)",950,440,"限时")],
      mats=[("白混凝土水渍",(176,178,174),0.9,0.0),("玻璃幕墙青",(70,130,150),0.2,0.8),("锈蚀钢",(96,76,62),0.8,0.7),
            ("深灰金属",(60,64,70),0.55,0.8),("青色灯带",(0,210,225),0.3,0.1),("橙色标识漆",(216,110,30),0.55,0.4),
            ("湿沥青",(44,48,50),0.65,0.1),("商铺招牌板",(200,196,188),0.6,0.2),("集装箱橙漆",(206,96,22),0.55,0.6),
            ("车辆残骸漆",(110,116,122),0.7,0.5),("橡胶轮胎",(24,24,26),0.95,0.0),("大理石地面",(188,186,180),0.35,0.1)]),
 dict(mode="搜打撤", name="02-极地科研站群", size=(1000, 800), target=180,
      sky=((40,60,90),(170,200,225)), ground=(205,214,222), accent=(255,140,40),
      zones=[("西渗透区",110,400),("主站区",500,480),("宿舍仓库区",300,580),("雷达站区",320,220),
             ("钻探井区",700,260),("东停机坪",880,400),("冰裂缝带",500,180),("雪原北",500,700)],
      cats=[("主站穹顶",1,"dome",(46,46,24),"盒体(可进)"),("实验室楼",6,"building",(36,24,16),"盒体(逐层可进)"),
            ("宿舍楼",10,"building",(30,16,12),"盒体(逐层可进)"),("仓库棚",12,"warehouse",(28,18,9),"盒体(可进)"),
            ("雷达天线阵",6,"antenna",(12,12,22),"圆柱"),("钻探井架",8,"crane",(14,14,30),"盒体"),
            ("燃料罐组",14,"tank",(7,7,9),"圆柱"),("连廊通道段",16,"pipe",(26,3.4,3.6),"盒体(可通行)"),
            ("雪地掩体",26,"cover",(3.6,1.2,1.2),"盒体"),("集装箱掩体",16,"container",(6,2.4,2.6),"盒体(可上顶)"),
            ("雪地车",10,"vehicle",(5.4,2.4,2.2),"盒体"),("冰裂缝段",10,"platform",(44,6,0.5),"无(坠落区)"),
            ("停机坪平台",6,"platform",(30,30,0.8),"盒体(可站)"),("照明灯塔",12,"antenna",(0.8,0.8,11),"圆柱"),
            ("供暖站小楼",8,"building",(16,12,8),"盒体(可进)"),("气象观测塔",5,"antenna",(3,3,24),"圆柱"),
            ("防风墙段",14,"wall",(18,0.8,3.4),"盒体")],
      points=[("渗透点","西渗透点",110,400,"出生"),("渗透点","北渗透点",500,740,"出生"),("渗透点","南渗透点",500,60,"出生"),
              ("渗透点","东渗透点",890,400,"出生"),("高价值搜刮区","主站实验室",500,480,"安保队"),
              ("中价值搜刮区","宿舍仓库",300,580,"巡逻队"),("中价值搜刮区","雷达站",320,220,"巡逻队"),
              ("中价值搜刮区","钻探井",700,260,"巡逻队"),("撤离点","冰面停机坪(清雪条件)",880,400,"条件撤离"),
              ("撤离点","西雪地车(常开慢)",70,400,"常开"),("撤离点","东运输机(暴风雪关闭)",920,560,"天气条件")],
      mats=[("极地白保温板",(222,226,230),0.65,0.2),("信号橙涂装",(216,98,16),0.5,0.6),("深灰金属",(62,68,76),0.55,0.8),
            ("冰面",(190,214,230),0.25,0.1),("积雪",(238,242,246),0.95,0.0),("深色玻璃",(26,46,66),0.15,0.9),
            ("锈蚀钢",(96,76,62),0.8,0.7),("青色灯带",(0,210,225),0.3,0.1),("混凝土",(152,154,152),0.9,0.0),
            ("集装箱蓝漆",(36,84,140),0.55,0.6),("橡胶履带",(26,26,28),0.95,0.0),("警示黄漆",(220,170,30),0.55,0.4)]),
 dict(mode="搜打撤", name="03-沙漠绿洲商队驿站", size=(1100, 880), target=195,
      sky=((70,90,130),(235,200,150)), ground=(196,164,112), accent=(255,140,40),
      zones=[("南渗透区",550,90),("金库水塔区",550,560),("环湖集市区",380,440),("太阳能阵区",760,620),
             ("商队车场",740,280),("绿洲湖",550,420),("西峡谷",140,440),("东峡谷",960,440),("驿站建筑群",550,700)],
      cats=[("商队金库楼",1,"building",(30,24,16),"盒体(逐层可进)"),("水塔",1,"tank",(10,10,34),"圆柱"),
            ("驿站旅店楼",10,"building",(24,16,14),"盒体(逐层可进)"),("集市棚屋",26,"shop",(7,6,4),"盒体(可进)"),
            ("太阳能板阵",18,"panel",(12,6,3.4),"盒体"),("商队货车",16,"vehicle",(8.4,2.8,3.4),"盒体"),
            ("仓库棚",12,"warehouse",(26,16,9),"盒体(可进)"),("土坯院墙段",20,"wall",(16,0.8,3),"盒体"),
            ("掩体工事",24,"cover",(3.4,1,1.1),"盒体"),("集装箱掩体",14,"container",(6,2.4,2.6),"盒体(可上顶)"),
            ("棕榈树组",14,"palm",(6,6,11),"圆柱"),("峡谷岩体",12,"rock",(20,14,22),"盒体"),
            ("水井泵站",6,"building",(10,8,6),"盒体(可进)"),("照明灯塔",8,"antenna",(0.8,0.8,11),"圆柱"),
            ("直升机坪平台",4,"platform",(26,26,0.6),"盒体(可站)"),("瞭望塔",5,"antenna",(4,4,18),"圆柱"),
            ("湖岸栈桥段",4,"bridge",(26,4,2),"盒体(可通行)")],
      points=[("渗透点","南渗透点",550,90,"出生"),("渗透点","西渗透点",140,440,"出生"),("渗透点","东渗透点",960,440,"出生"),
              ("渗透点","北渗透点",550,800,"出生"),("高价值搜刮区","商队金库+水塔",550,560,"护卫队"),
              ("中价值搜刮区","环湖集市",380,440,"巡逻队"),("中价值搜刮区","太阳能板阵",760,620,"巡逻队"),
              ("中价值搜刮区","商队车场",740,280,"巡逻队"),("撤离点","南沙地直升机(常开)",550,70,"常开"),
              ("撤离点","西峡谷车队(信物条件)",120,440,"条件撤离"),("撤离点","东峡谷出口(限时)",980,440,"限时")],
      mats=[("土坯墙",(186,150,104),0.95,0.0),("白灰墙面",(228,220,202),0.85,0.0),("信号橙涂装",(216,98,16),0.5,0.6),
            ("深灰金属",(62,64,68),0.55,0.8),("太阳能板蓝",(28,58,110),0.25,0.7),("锈蚀钢",(104,76,54),0.8,0.7),
            ("棕榈叶绿",(62,120,62),0.9,0.0),("湖水青",(52,150,160),0.2,0.1),("沙地",(206,176,124),1.0,0.0),
            ("集市帆布",(196,120,70),0.9,0.0),("集装箱绿漆",(44,110,80),0.55,0.6),("橡胶轮胎",(26,26,28),0.95,0.0)]),
]

SUBPARTS = {
 "tower":["主体塔身","顶部舱体","观景玻璃带","天线阵列","基座裙楼"], "warehouse":["主体墙体","屋顶结构","大门系统","侧窗带","基座地台"],
 "container":["波纹侧壁","双开门","顶板","角柱角件","锁杆铰链"], "crane":["立柱塔身","吊臂桁架","吊钩滑车","驾驶舱","底座轨道"],
 "tank":["罐体外壳","顶部封头","爬梯平台","管线接口","基座围堰"], "platform":["台面结构","边缘灯带","支撑柱组","坡道接口","标识涂层"],
 "gate":["门楼主体","闸门扇体","控制舱","警示灯带","基座"], "cover":["掩体主体","顶部压条","侧翼板","锚固脚","涂层标识"],
 "barrier":["障体主体","反光标识带","锚固桩","连接铰链","警示涂层"], "antenna":["塔杆主体","天线阵子","馈线管","基座机柜","航障灯"],
 "vehicle":["车体主体","驾驶舱","轮组履带","货厢舱体","灯光组"], "pipe":["管体段","支架组","法兰接口","阀门组","保温层"],
 "bridge":["桥面结构","主梁桁架","栏杆组","桥墩基础","伸缩缝"], "wall":["墙体段","顶部压顶","扶壁柱","基础条","涂层标识"],
 "building":["主体结构","立面窗带","屋顶设备","入口门厅","基座裙边"], "shop":["店面主体","橱窗门面","招牌板","雨棚","基座台阶"],
 "billboard":["牌面结构","支撑立柱","照明灯组","检修梯","基座"], "dome":["穹顶壳体","环梁结构","气闸入口","采光带","基座环"],
 "panel":["光伏板面","支架组","逆变器箱","线缆槽","基础墩"], "palm":["树干","羽状叶冠","椰果组","根部土丘","护树格栅"],
 "rock":["主体岩体","裂隙面","风化层","碎石堆","基底"],
}
DEFAULT_SUB = ["主体结构","顶部构件","侧面构件","接口构件","基座"]

def build_catalog(m):
    rng = random.Random(hashlib.md5(m["name"].encode()).hexdigest())
    elems, idx = [], 0
    total = sum(c[1] for c in m["cats"])
    assert total == m["target"], (m["name"], total, m["target"])
    for cname, count, shape, (L, Wd, Ht), coll in m["cats"]:
        for i in range(count):
            idx += 1
            zone = m["zones"][3 if m["mode"]=="战场争夺" else 1] if count == 1 else m["zones"][(idx * 7 + i * 3) % len(m["zones"])]
            # 坐标: 分区中心 + 确定性网格抖动, 夹在图内
            gx = (idx % 13 - 6) * 26 + rng.uniform(-14, 14)
            gy = ((idx // 13) % 11 - 5) * 24 + rng.uniform(-12, 12)
            x = zone[1] if count == 1 else max(30, min(m["size"][0] - 30, zone[1] + gx))
            y = zone[2] if count == 1 else max(30, min(m["size"][1] - 30, zone[2] + gy))
            s = rng.uniform(0.85, 1.2)
            dims = (round(L * s, 1), round(Wd * rng.uniform(0.9, 1.1), 1), round(Ht * rng.uniform(0.9, 1.15), 1))
            name = cname if count == 1 else f"{zone[0]}·{cname}{i+1:02d}"
            pool=[0,2,3,5,9,10]; mats=[m["mats"][pool[idx%len(pool)]%len(m["mats"])]]+[m["mats"][(idx+k*3)%len(m["mats"])] for k in (1,2)]
            elems.append(dict(id=f"E{idx:03d}", name=name, cat=cname, shape=shape, dims=dims,
                              x=round(x), y=round(y), rot=int(rng.choice([0,0,0,15,-15,30,-30,45,90])),
                              coll=coll, zone=zone[0], mats=mats,
                              faces=int(max(200, dims[0] * dims[2] * 90))))
    return elems

# ---------------- 绘制 ----------------
_bgcache={}
def bg(m, night=False, clay=False, topo=False):
    key=(m["name"],night,clay,topo)
    if key in _bgcache:
        img=_bgcache[key].copy(); return img, ImageDraw.Draw(img), int(H*0.78)
    if topo: top, bot = (18,22,30), (10,12,16)
    elif clay: top, bot = (232,234,236), (205,208,212)
    elif night: top, bot = (8,12,26), (26,34,54)
    else: top, bot = m["sky"]
    arr = np.zeros((H, W, 3), np.uint8)
    for i in range(3):
        arr[:, :, i] = np.linspace(top[i], bot[i], H)[:, None]
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    gy = int(H * 0.78)
    gcol = (200,202,205) if clay else (24,28,36) if topo else shade(m["ground"], 0.45) if night else m["ground"]
    d.rectangle([0, gy, W, H], fill=gcol)
    for i in range(0, W, 128):
        d.line([i, gy, i - 220, H], fill=(140,150,160), width=2)
    d.line([0, gy, W, gy], fill=(200,208,216), width=3)
    _bgcache[key]=img.copy()
    return img, d, gy

def iso_box(d, cx, base, w, dep, h, col, clay=False, topo=False, ribs=False, windows=0, rng=None):
    # 等距盒: 前面/侧面/顶面
    dx, dy = dep * 0.52, -dep * 0.30
    x0, x1, yb, yt = cx - w/2, cx + w/2, base, base - h
    front = [(x0,yb),(x1,yb),(x1,yt),(x0,yt)]
    side = [(x1,yb),(x1+dx,yb+dy),(x1+dx,yt+dy),(x1,yt)]
    top = [(x0,yt),(x1,yt),(x1+dx,yt+dy),(x0+dx,yt+dy)]
    if topo:
        for p in (front, side, top):
            d.polygon(p, outline=(120,220,255), width=3)
        for t in np.linspace(0, 1, 9):
            d.line([x0 + w*t, yb, x0 + w*t, yt], fill=(70,140,175), width=1)
            d.line([x0, yb - h*t, x1, yb - h*t], fill=(70,140,175), width=1)
            d.line([x1 + dx*t, yb + dy*t, x1 + dx*t, yt + dy*t], fill=(70,140,175), width=1)
        return (x0, yt+dy, x1+dx, yb)
    cf = (238,238,240) if clay else col
    d.polygon(side, fill=shade(cf, 0.62), outline=(30,30,34), width=3)
    d.polygon(front, fill=cf, outline=(30,30,34), width=3)
    d.polygon(top, fill=shade(cf, 1.18), outline=(30,30,34), width=3)
    if ribs:
        n = max(4, int(w / 46))
        for i in range(1, n):
            x = x0 + w * i / n
            d.line([x, yb-6, x, yt+6], fill=shade(cf,0.72), width=5)
            d.line([x+7, yb-6, x+7, yt+6], fill=shade(cf,1.12), width=3)
    if windows and not clay:
        cols = max(2, int(w / 95)); rows = max(1, int(h / 95))
        for r in range(rows):
            for c in range(cols):
                wx = x0 + 26 + c * (w - 52) / max(1, cols-1) if cols > 1 else cx
                wy = yt + 34 + r * (h - 68) / max(1, rows-1) if rows > 1 else (yt+yb)/2
                lit = rng and rng.random() < 0.35
                d.rectangle([wx-17, wy-13, wx+17, wy+13],
                            fill=(255,196,90) if lit else (28,52,72), outline=(20,24,30), width=2)
    return (x0, yt+dy, x1+dx, yb)

def draw_shape(d, m, e, cx, base, scale, mode, rng, sub=None):
    # mode: effect/clay/topo/night ; sub=子件名时画子件
    L, Wd, Ht = e["dims"]
    shape = e["shape"]
    col = e["mats"][0][1]
    clay, topo = mode == "clay", mode == "topo"
    w = min(1150, max(300, L * scale)); dep = min(520, max(120, Wd * scale * 0.9))
    h = min(760, max(90, Ht * scale))
    if sub is not None:
        w, dep, h = w*0.72, dep*0.8, h*0.55
        if any(k in sub for k in ("顶","盖","封头","穹")): h *= 0.45
        if any(k in sub for k in ("基座","底","基础","地台","围堰")): h *= 0.4
        if any(k in sub for k in ("门","扇","窗","牌面","板面","侧壁","墙")): dep *= 0.35
        if any(k in sub for k in ("杆","柱","塔杆","树干","立柱")): w *= 0.3
    if shape in ("tank","antenna") or (sub and any(k in sub for k in ("罐体","塔杆","树干"))):
        rx = w/2 * (0.55 if shape=="antenna" else 1)
        body = (cx-rx, base-h, cx+rx, base)
        if topo:
            d.rectangle(body, outline=(120,220,255), width=3)
            for t in np.linspace(0,1,7): d.line([cx-rx+2*rx*t, base, cx-rx+2*rx*t, base-h], fill=(70,140,175), width=1)
            for t in np.linspace(0,1,9): d.line([cx-rx, base-h*t, cx+rx, base-h*t], fill=(70,140,175), width=1)
        else:
            cf = (238,238,240) if clay else col
            d.rectangle(body, fill=cf, outline=(30,30,34), width=3)
            d.rectangle([cx-rx, base-h, cx-rx*0.35, base], fill=shade(cf,1.15))
            d.rectangle([cx+rx*0.45, base-h, cx+rx, base], fill=shade(cf,0.6))
            d.ellipse([cx-rx, base-h-34, cx+rx, base-h+34], fill=shade(cf,1.2), outline=(30,30,34), width=3)
            if shape == "antenna" and not clay:
                for i, yy in enumerate(range(int(base-h)+40, int(base)-30, 90)):
                    d.line([cx-rx-70, yy, cx+rx+70, yy], fill=shade(cf,0.7), width=7)
                d.ellipse([cx-13, base-h-58, cx+13, base-h-32], fill=(255,60,50))
        return (cx-rx-80, base-h-70, cx+rx+80, base)
    if shape == "dome":
        bbox = iso_box(d, cx, base, w, dep, h*0.35, col, clay, topo)
        cf = (238,238,240) if clay else col
        if topo: d.arc([cx-w/2, base-h, cx+w/2, base-h*0.1], 180, 360, fill=(120,220,255), width=3)
        else:
            d.pieslice([cx-w/2, base-h, cx+w/2, base-h*0.05], 180, 360, fill=shade(cf,1.1), outline=(30,30,34), width=3)
            for t in (-0.6,-0.3,0,0.3,0.6):
                d.arc([cx-w/2+abs(t)*120, base-h+abs(t)*60, cx+w/2-abs(t)*120, base-h*0.05], 180, 360, fill=shade(cf,0.7), width=3)
        return (cx-w/2, base-h, cx+w/2+dep*0.5, base)
    if shape == "crane":
        bbox = iso_box(d, cx-w*0.28, base, w*0.22, dep*0.7, h, col, clay, topo)
        cf = (238,238,240) if clay else m["accent"]
        lc = (120,220,255) if topo else cf
        top_y = base - h
        d.line([cx-w*0.39, top_y, cx+w*0.52, top_y-26], fill=lc, width=16)
        d.line([cx-w*0.39, top_y+44, cx+w*0.52, top_y-26], fill=lc, width=6)
        d.line([cx+w*0.42, top_y-20, cx+w*0.42, top_y+h*0.45], fill=lc, width=5)
        d.rectangle([cx+w*0.42-42, top_y+h*0.45, cx+w*0.42+42, top_y+h*0.45+58],
                    fill=None if topo else shade(col,0.9), outline=lc, width=4)
        return (cx-w*0.45, top_y-40, cx+w*0.55, base)
    if shape == "bridge":
        cf = (238,238,240) if clay else col
        deck_y = base - h*0.55
        if topo:
            d.rectangle([cx-w/2, deck_y, cx+w/2, deck_y+36], outline=(120,220,255), width=3)
            for t in np.linspace(0,1,13): d.line([cx-w/2+w*t, deck_y, cx-w/2+w*t, deck_y+36], fill=(70,140,175), width=1)
        else:
            d.polygon([(cx-w/2,deck_y),(cx+w/2,deck_y),(cx+w/2+dep*0.4,deck_y-dep*0.22),(cx-w/2+dep*0.4,deck_y-dep*0.22)],
                      fill=shade(cf,1.15), outline=(30,30,34), width=3)
            d.rectangle([cx-w/2, deck_y, cx+w/2, deck_y+40], fill=cf, outline=(30,30,34), width=3)
            d.line([cx-w/2, deck_y-52, cx+w/2, deck_y-52], fill=shade(cf,0.7), width=7)
            for t in np.linspace(0,1,11):
                d.line([cx-w/2+w*t, deck_y-52, cx-w/2+w*t, deck_y], fill=shade(cf,0.7), width=5)
        for px in (cx-w*0.34, cx+w*0.30):
            d.rectangle([px-30, min(deck_y+40, base-12), px+30, base], fill=None if topo else shade(cf,0.65),
                        outline=(120,220,255) if topo else (30,30,34), width=3)
        return (cx-w/2, deck_y-70, cx+w/2+dep*0.4, base)
    if shape == "rock":
        cf = (238,238,240) if clay else col
        pts = [(cx-w/2,base),(cx-w*0.36,base-h*0.62),(cx-w*0.12,base-h),(cx+w*0.22,base-h*0.86),
               (cx+w*0.42,base-h*0.45),(cx+w/2,base)]
        if topo:
            d.polygon(pts, outline=(120,220,255), width=3)
            for p in pts[1:-1]: d.line([cx, base, p[0], p[1]], fill=(70,140,175), width=1)
        else:
            d.polygon(pts, fill=cf, outline=(30,30,34), width=3)
            d.polygon([(cx-w*0.12,base-h),(cx+w*0.22,base-h*0.86),(cx+w*0.1,base),(cx-w*0.2,base)], fill=shade(cf,0.72))
            d.polygon([(cx-w*0.36,base-h*0.62),(cx-w*0.12,base-h),(cx-w*0.2,base),(cx-w/2,base)], fill=shade(cf,1.12))
        return (cx-w/2, base-h, cx+w/2, base)
    if shape == "palm":
        cf = (238,238,240) if clay else (120,92,60)
        d.line([cx, base, cx+36, base-h*0.82], fill=(120,220,255) if topo else cf, width=26)
        leaf = (120,220,255) if topo else ((238,238,240) if clay else (62,130,66))
        for ang in range(-165, -10, 24):
            ex = cx+36+math.cos(math.radians(ang))*w*0.62; ey = base-h*0.82+math.sin(math.radians(ang))*h*0.34
            d.line([cx+36, base-h*0.82, ex, ey], fill=leaf, width=13)
            d.line([ex, ey, ex+math.cos(math.radians(ang+38))*90, ey+66], fill=leaf, width=9)
        return (cx-w*0.65, base-h, cx+w*0.7, base)
    if shape == "panel":
        cf = (238,238,240) if clay else (28,58,110)
        pts = [(cx-w/2,base-h*0.25),(cx+w/2,base-h*0.85),(cx+w/2,base-h*0.55),(cx-w/2,base+6)]
        if topo:
            d.polygon(pts, outline=(120,220,255), width=3)
            for t in np.linspace(0,1,7):
                d.line([cx-w/2+w*t, base-h*0.25-h*0.6*t+6*t, cx-w/2+w*t, base+6-h*0.61*t], fill=(70,140,175), width=1)
        else:
            d.polygon(pts, fill=cf, outline=(30,30,34), width=3)
            for t in np.linspace(0,1,9):
                d.line([cx-w/2+w*t, base-h*0.25-h*0.6*t, cx-w/2+w*t, base+6-h*0.61*t], fill=shade(cf,1.7), width=3)
            for sx in (cx-w*0.34, cx+w*0.3):
                d.line([sx, base, sx, base-h*0.5], fill=(70,74,80), width=12)
        return (cx-w/2, base-h, cx+w/2, base)
    # 通用盒体类
    ribs = shape == "container"
    win = 1 if shape in ("building","tower","shop","warehouse") else 0
    bbox = iso_box(d, cx, base, w, dep, h, col, clay, topo, ribs=ribs, windows=win, rng=rng)
    if shape == "tower" and sub is None:
        iso_box(d, cx, base-h, w*0.55, dep*0.6, h*0.22, m["accent"] if not clay else col, clay, topo, windows=win, rng=rng)
        if not topo:
            d.line([cx, base-h*1.22, cx, base-h*1.38], fill=(60,64,70), width=7)
            d.ellipse([cx-10, base-h*1.38-20, cx+10, base-h*1.38], fill=(255,60,50) if not clay else (200,200,200))
    if shape in ("warehouse","shop","gate") and not clay and not topo:
        dw, dh = min(190, w*0.3), min(h*0.62, 300)
        d.rectangle([cx-dw/2, base-dh, cx+dw/2, base], fill=shade(col,0.45), outline=(24,26,30), width=4)
        for i in range(1,5):
            d.line([cx-dw/2, base-dh*i/5, cx+dw/2, base-dh*i/5], fill=shade(col,0.75), width=3)
        if shape == "shop":
            d.rectangle([cx-w*0.42, base-h-56, cx+w*0.42, base-h-6], fill=m["accent"], outline=(24,26,30), width=3)
    if shape == "vehicle" and not topo:
        for wx in (cx-w*0.32, cx+w*0.3):
            d.ellipse([wx-52, base-104, wx+52, base], fill=(22,22,26), outline=(90,94,100), width=8)
            d.ellipse([wx-20, base-72, wx+20, base-32], fill=(150,154,160))
    if shape == "platform" and not clay and not topo:
        for t in np.linspace(0.06, 0.94, 7):
            x = cx - w/2 + w*t
            d.ellipse([x-11, base-h-12, x+11, base-h+10], fill=m["accent"])
    return bbox

def label(d, m, e, title, note="程序工程示意渲染 · 非真实网格导出"):
    d.rectangle([0,0,W,118], fill=(12,16,22))
    d.rectangle([0,118,W,124], fill=m["accent"])
    d.text((36,22), f"{e['id']} {e['name']}", font=F(44), fill=(245,246,248))
    d.text((36,70), title, font=F(27), fill=(255,196,120))
    tw = d.textlength(note, font=F(25))
    d.text((W-tw-36, 34), note, font=F(25), fill=(170,182,196))
    dims = f"{e['dims'][0]}×{e['dims'][1]}×{e['dims'][2]}m  坐标({e['x']},{e['y']}) 旋转{e['rot']}°"
    tw2 = d.textlength(dims, font=F(25))
    d.text((W-tw2-36, 70), dims, font=F(25), fill=(200,208,218))

def scale_figure(d, x, base, px_per_m, clay=False):
    h = max(56, 1.8 * px_per_m); u = h/56
    c = (90,94,100) if clay else (20,24,30)
    d.ellipse([x-7*u, base-h, x+7*u, base-h+14*u], fill=c)
    d.line([x, base-h+14*u, x, base-h*0.45], fill=c, width=max(3,int(6*u)))
    d.line([x, base-h*0.45, x-11*u, base], fill=c, width=max(3,int(5*u)))
    d.line([x, base-h*0.45, x+11*u, base], fill=c, width=max(3,int(5*u)))
    d.line([x, base-h+22*u, x-14*u, base-h*0.55], fill=c, width=max(3,int(4*u)))
    d.line([x, base-h+22*u, x+14*u, base-h*0.55], fill=c, width=max(3,int(4*u)))
    d.text((x-30, base+12), "1.8m", font=F(24), fill=c)

def render(m, e, kind, sub=None):
    rng = random.Random(hashlib.md5((e["id"]+e["name"]+kind+(sub or "")).encode()).hexdigest())
    mode = "clay" if "白膜" in kind else "topo" if "拓扑" in kind else "night" if "灯光" in kind else "effect"
    img, d, gy = bg(m, night=(mode=="night"), clay=(mode=="clay"), topo=(mode=="topo"))
    L, Wd, Ht = e["dims"]
    scale = min(1050/max(L,1), 590/max(Ht,1), 85)
    scale = max(3.0, scale)
    base = gy + 60
    title = kind + (f" · 子件:{sub}" if sub else "")
    if "俯视" in kind or "平面" in kind:
        # 俯视平面
        pw = min(1300, max(420, L*scale)); pd = min(640, max(220, Wd*scale*1.6))
        x0, y0 = W/2-pw/2, 560-pd/2
        cf = (238,238,240) if mode=="clay" else e["mats"][0][1]
        if mode == "topo":
            d.rectangle([x0,y0,x0+pw,y0+pd], outline=(120,220,255), width=4)
            for t in np.linspace(0,1,11):
                d.line([x0+pw*t,y0,x0+pw*t,y0+pd], fill=(70,140,175), width=1)
                d.line([x0,y0+pd*t,x0+pw,y0+pd*t], fill=(70,140,175), width=1)
        else:
            d.rectangle([x0,y0,x0+pw,y0+pd], fill=cf, outline=(28,30,34), width=4)
            d.rectangle([x0+pw*0.08,y0+pd*0.1,x0+pw*0.92,y0+pd*0.9], outline=shade(cf,0.65), width=4)
            for t in np.linspace(0.15,0.85,6):
                d.line([x0+pw*t,y0+pd*0.1,x0+pw*t,y0+pd*0.9], fill=shade(cf,0.8), width=3)
        d.line([x0, y0+pd+54, x0+pw, y0+pd+54], fill=(240,240,240), width=4)
        d.text((W/2-90, y0+pd+68), f"长 {L}m", font=F(32), fill=(240,240,240))
        d.text((x0+pw+30, 540), f"宽 {Wd}m", font=F(32), fill=(240,240,240))
        d.polygon([(W/2, y0-96),(W/2-24,y0-48),(W/2+24,y0-48)], fill=m["accent"])
        d.text((W/2+36, y0-92), "北 N", font=F(34), fill=(240,240,240))
    elif "爆炸" in kind:
        subs = SUBPARTS.get(e["shape"], DEFAULT_SUB)
        for i, s in enumerate(subs):
            yy = base - i*128
            draw_shape(d, m, e, W/2-140, yy, scale*0.62, mode, rng, sub=s)
            d.line([W/2+330, yy-40, W/2+470, yy-40], fill=m["accent"], width=4)
            d.text((W/2+486, yy-62), f"{i+1:02d} {s}", font=F(36), fill=(245,246,248) if mode!="clay" else (40,44,50))
        scale_figure(d, 250, base, scale*0.62, clay=(mode=="clay"))
    elif "剖面" in kind:
        bbox = draw_shape(d, m, e, W/2-160, base, scale, mode, rng, sub=sub)
        x0,y0,x1,y1 = bbox
        d.rectangle([W/2-160, y0, x1+30, base], outline=(255,120,90), width=5)
        d.line([W/2-160, y0-30, W/2-160, base+30], fill=(255,90,60), width=5)
        for i, t in enumerate(np.linspace(0.12,0.88,4)):
            yy = base - (base-y0)*t
            d.line([W/2-160, yy, x1-40, yy], fill=(255,220,180), width=4)
            d.text((x1-30, yy-20), f"层{i+1} 净高{round(Ht*t,1)}m", font=F(28), fill=(245,246,248))
        d.text((W/2-300, y0-84), "剖切面 A-A", font=F(36), fill=(255,150,110))
        scale_figure(d, 250, base, scale, clay=(mode=="clay"))
    elif "材质配色" in kind:
        for i, (mn, mc, rough, metal) in enumerate(e["mats"] + [("攻方标识色",(220,60,50),0.5,0.2),("守方标识色",(50,110,220),0.5,0.2),("自发光灯带",m["accent"],0.3,0.1)]):
            x = 190 + (i%3)*600; y = 250 + (i//3)*390
            d.rounded_rectangle([x,y,x+500,y+270], 22, fill=mc, outline=(240,240,240), width=4)
            for k in range(26):
                rx, ry = rng.uniform(x+8,x+492), rng.uniform(y+8,y+262)
                d.ellipse([rx,ry,rx+rng.uniform(8,44),ry+rng.uniform(5,22)], fill=shade(mc, rng.uniform(0.82,1.16)))
            d.text((x, y+286), mn, font=F(34), fill=(245,246,248))
            d.text((x, y+330), f"#{mc[0]:02X}{mc[1]:02X}{mc[2]:02X} 粗糙{rough} 金属{metal}", font=F(27), fill=(190,200,212))
    elif "UV" in kind:
        # UV展开示意: 岛屿矩形
        d.rectangle([330,190,1718,1010], outline=(120,220,255), width=4)
        for t in np.linspace(0,1,9):
            d.line([330+1388*t,190,330+1388*t,1010], fill=(70,140,175), width=1)
            d.line([330,190+820*t,1718,190+820*t], fill=(70,140,175), width=1)
        subs = SUBPARTS.get(e["shape"], DEFAULT_SUB)
        cols = [(255,140,40),(0,210,225),(120,220,120),(240,200,80),(220,110,200)]
        for i, s in enumerate(subs):
            x = 380 + (i%3)*450; y = 250 + (i//3)*380
            d.rectangle([x,y,x+390,y+300], outline=cols[i%5], width=5)
            for t in np.linspace(0,1,6):
                d.line([x+390*t,y,x+390*t,y+300], fill=cols[i%5], width=1)
                d.line([x,y+300*t,x+390,y+300*t], fill=cols[i%5], width=1)
            d.text((x+14,y+12), s, font=F(30), fill=cols[i%5])
        d.text((330,1030), "UV0展开示意(无重叠/岛间距>=4纹素) · UV1光照独立展开 · 非真实网格导出", font=F(28), fill=(190,220,240))
    elif "LOD" in kind or "碰撞" in kind:
        for i, (lab, f) in enumerate([("LOD0 100%",1.0),("LOD1 50%",0.78),("LOD2 25%",0.56)]):
            cx = 430 + i*590
            draw_shape(d, m, e, cx, base, scale*0.52*f+2, mode, rng, sub=sub)
            d.text((cx-110, base+36), lab, font=F(34), fill=(245,246,248))
            d.text((cx-110, base+84), f"面数<={int(e['faces']*[1,0.5,0.25][i])}", font=F(27), fill=(190,200,212))
        if "碰撞" in kind:
            d.rectangle([240,300,1180,base], outline=(255,80,60), width=6)
            d.text((260,240), f"碰撞体:{e['coll']} 盒 {L}x{Wd}x{Ht}m", font=F(36), fill=(255,150,120))
    elif "位置对照" in kind or "坐标" in kind:
        # 地图平面位置
        mw, mh = m["size"]; pw, ph = 1500, 780
        x0, y0 = (W-pw)/2, 210
        d.rectangle([x0,y0,x0+pw,y0+ph], fill=(34,44,54), outline=(200,210,220), width=4)
        for zn, zx, zy in m["zones"]:
            px, py = x0+pw*zx/mw, y0+ph*(1-zy/mh)
            d.ellipse([px-9,py-9,px+9,py+9], fill=(140,160,180))
            d.text((px+14,py-16), zn, font=F(24), fill=(180,196,212))
        px, py = x0+pw*e["x"]/mw, y0+ph*(1-e["y"]/mh)
        d.ellipse([px-26,py-26,px+26,py+26], outline=m["accent"], width=7)
        d.line([px-52,py,px+52,py], fill=m["accent"], width=5); d.line([px,py-52,px,py+52], fill=m["accent"], width=5)
        d.text((px+40,py-58), f"{e['id']} ({e['x']},{e['y']}) 旋转{e['rot']}°", font=F(34), fill=(255,210,150))
        d.text((x0, y0+ph+22), f"地图 {mw}x{mh}m · 原点西南角 · x东 y北 · 1.8m比例尺见主图", font=F(27), fill=(190,200,212))
    else:
        # 视角类: 正面/左侧/背面/右前45/单体/入口近景/夜晚
        view_scale = scale * (1.18 if "近景" in kind else 1.0)
        if "正面" in kind or "背面" in kind:
            # 正交立面
            w = min(1250, max(360, L*view_scale)); h = min(740, max(110, Ht*view_scale))
            cf = (238,238,240) if mode=="clay" else e["mats"][0][1]
            if mode == "topo":
                d.rectangle([W/2-w/2,base-h,W/2+w/2,base], outline=(120,220,255), width=4)
                for t in np.linspace(0,1,11):
                    d.line([W/2-w/2+w*t,base,W/2-w/2+w*t,base-h], fill=(70,140,175), width=1)
                    d.line([W/2-w/2,base-h*t,W/2+w/2,base-h*t], fill=(70,140,175), width=1)
            else:
                d.rectangle([W/2-w/2,base-h,W/2+w/2,base], fill=cf, outline=(28,30,34), width=4)
                if e["shape"] in ("building","tower","shop","warehouse"):
                    cols = max(2,int(w/110)); rows = max(1,int(h/110))
                    for r in range(rows):
                        for c in range(cols):
                            wx = W/2-w/2+44+c*(w-88)/max(1,cols-1); wy = base-h+44+r*(h-88)/max(1,rows-1)
                            lit = mode=="night" and rng.random()<0.6
                            d.rectangle([wx-22,wy-16,wx+22,wy+16], fill=(255,196,90) if lit else (28,52,72), outline=(20,24,30), width=2)
                if e["shape"]=="container":
                    for i in range(1,int(w/52)):
                        d.line([W/2-w/2+i*52,base-8,W/2-w/2+i*52,base-h+8], fill=shade(cf,0.72), width=6)
                dw = min(200,w*0.24); dh = min(h*0.6,320)
                d.rectangle([W/2-dw/2,base-dh,W/2+dw/2,base], fill=shade(cf,0.42), outline=(22,24,28), width=4)
            d.line([W/2-w/2,base+44,W/2+w/2,base+44], fill=(240,240,240), width=4)
            d.text((W/2-80,base+58), f"{L}m", font=F(30), fill=(240,240,240))
            scale_figure(d, W/2-w/2-130, base, view_scale, clay=(mode=="clay"))
        elif "左侧" in kind:
            e2 = dict(e); e2["dims"] = (Wd, L, Ht)
            draw_shape(d, m, e2, W/2-80, base, view_scale, mode, rng, sub=sub)
            scale_figure(d, 260, base, view_scale, clay=(mode=="clay"))
        else:
            draw_shape(d, m, e, W/2-90, base, view_scale, mode, rng, sub=sub)
            scale_figure(d, 260, base, view_scale, clay=(mode=="clay"))
            if mode == "night":
                for i in range(46):
                    x, y = rng.uniform(80,W-80), rng.uniform(150,base-160)
                    d.ellipse([x,y,x+7,y+7], fill=(255,210,130))
    label(d, m, e, title)
    return img

MAIN_KINDS = ["01-效果单体","02-白膜单体","03-白膜正面","04-白膜左侧","05-白膜背面","06-白膜右前45","07-白膜俯视",
              "08-效果正面","09-效果左侧","10-效果背面","11-效果右前45","12-效果爆炸拆解","13-白膜爆炸拆解",
              "14-材质配色","15-灯光规格","16-剖面图","17-拓扑布线图","18-UV展开图","19-LOD规格图","20-碰撞规格图","21-位置对照图"]
SUB_KINDS = ["01-效果正面","02-效果左侧","03-效果背面","04-效果右前45","05-效果俯视","06-白膜正面","07-白膜左侧",
             "08-白膜背面","09-白膜右前45","10-白膜俯视","11-拓扑布线图"]

def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "JPEG", quality=68)

def pbr_pool(m, map_dir):
    pool = os.path.join(map_dir, "_材质池")
    os.makedirs(pool, exist_ok=True)
    for mn, mc, rough, metal in m["mats"]:
        d = os.path.join(pool, mn); os.makedirs(d, exist_ok=True)
        if os.path.exists(os.path.join(d, "颜色_Color.jpg")): continue
        rng = np.random.default_rng(abs(hash(mn)) % 99999)
        n = rng.random((512,512)).astype(np.float32)
        n = np.array(Image.fromarray((n*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)/255
        # 无缝: 镜像平铺到2048
        tile = np.block([[n, n[:, ::-1]],[n[::-1], n[::-1, ::-1]]])
        tile = np.tile(tile, (2,2))[:2048,:2048]
        col = np.zeros((2048,2048,3), np.uint8)
        for i in range(3): col[:,:,i] = np.clip(mc[i]*(0.82+0.36*tile),0,255)
        Image.fromarray(col).save(os.path.join(d,"颜色_Color.jpg"), quality=90)
        gx = np.gradient(tile, axis=1); gy = np.gradient(tile, axis=0)
        nor = np.zeros((2048,2048,3), np.uint8)
        nor[:,:,0] = np.clip(128-gx*900,0,255); nor[:,:,1] = np.clip(128-gy*900,0,255); nor[:,:,2] = 235
        Image.fromarray(nor).save(os.path.join(d,"法线_Normal.jpg"), quality=90)
        rgh = np.clip((rough*255)*(0.85+0.3*tile),0,255).astype(np.uint8)
        Image.fromarray(np.dstack([rgh]*3)).save(os.path.join(d,"粗糙度_Roughness.jpg"), quality=90)
        emi = np.zeros((2048,2048,3), np.uint8)
        if "灯带" in mn or "自发光" in mn:
            for i in range(3): emi[:,:,i] = mc[i]
        Image.fromarray(emi).save(os.path.join(d,"自发光_Emissive.jpg"), quality=90)
        with open(os.path.join(d,"材质说明.md"),"w") as f:
            f.write(f"# {mn}\n- 贴图: 2048x2048 无缝平铺(镜像平铺周期噪声, 程序派生非烘焙)\n"
                    f"- 通道: 颜色/法线/粗糙度/自发光\n- 基础色 #{mc[0]:02X}{mc[1]:02X}{mc[2]:02X} 粗糙度{rough} 金属度{metal}\n"
                    f"- 法线由高度场求导; 正式版同名烘焙替换\n")

def build_card(m, e):
    L,Wd,Ht = e["dims"]; subs = SUBPARTS.get(e["shape"], DEFAULT_SUB)
    sub_rows = "\n".join(f"| {i+1:02d}-{s} | 见子件拆分/{i+1:02d}-{s}/参数卡.md | {round(L*(0.9-i*0.12),1)}x{round(Wd*0.8,1)}x{round(Ht*(0.7-i*0.09),1)} | 相对中心({round((i-2)*L*0.14,1)},0,{round(Ht*i*0.16,1)}) | {e['mats'][i%3][0]} |" for i,s in enumerate(subs))
    return f"""# {e['id']} {e['name']} 构建卡

## 0. 来源如实标注
- 主图{len(MAIN_KINDS)}张2048x1152: 程序工程示意渲染(等距/正交示意), 非AI实拍、非真实网格导出; 形体以本卡尺寸数值为准。
- 子件{len(subs)}件 x {len(SUB_KINDS)}张: 单物件单视角程序示意; 拓扑图为布线示意无网格, 须在DCC按四边面流向重拓扑。
- 材质{len(e['mats'])}种: PBR四通道2048x2048程序派生(镜像平铺噪声, 法线高度场求导, 非烘焙), 与地图_材质池硬链接同文件。

## 1. 基本参数(照抄元素清单, 不许改)
| 项 | 值 |
|---|---|
| 元素 | {e['name']} ({e['cat']}) |
| 所属分区 | {e['zone']} |
| 尺寸(m) | {L}x{Wd}x{Ht} (长x宽y高z) |
| 面数预算 | LOD0<={e['faces']}面, LOD1<={e['faces']//2}, LOD2<={e['faces']//4} |
| 碰撞 | {e['coll']} |
| 摆放坐标 | ({e['x']},{e['y']}) 中心点, 地图西南角原点 x东 y北, 单位米 |
| 旋转 | {e['rot']}° |
| 材质 | {' / '.join(x[0] for x in e['mats'])} |
| 原点/导出 | 元素底部中心; FBX/GLB 单位米 Y轴向上 |
| 命名 | SM_{e['id']}_<子件> / T_{e['id']}_<材质>_D|N|R|E / M_{e['id']}_<材质> |

## 2. 子件配方
| 子件 | 图纸 | 尺寸(m) | 位置 | 材质 |
|---|---|---|---|---|
{sub_rows}

## 3. 照书施工步骤
1. 在关卡中以({e['x']},{e['y']})为中心建{L}x{Wd}m参考框, 旋转{e['rot']}°, 框线锁死不许挪。
2. 先放基座/主体结构子件, 外廓对齐参考框, 高度{Ht}m以剖面图16为准。
3. 按子件编号01->{len(subs):02d}逐件装配, 每件对照其效果正/左/背/右前45/俯视五图核轮廓, 偏差<=2%。
4. UV0展开无重叠; UV1光照独立展开岛间距>=4纹素; 材质套材质PBR拆分四通道, 平铺密度1次/2m。
5. 碰撞按"{e['coll']}"做简化体, 尺寸{L}x{Wd}x{Ht}, 不堵路线净宽; 导航网格绕碰撞体。
6. LOD三级面数照第1节, 切换距离40/90/180m(大战场尺度); LOD2可合并子件关自发光细节。
7. 对照01效果单体/02白膜单体/12爆炸图验收: 子件齐全、配色照14材质配色、无文字无Logo(标识件除外)。
8. 坐标旋转复核后导出, 命名照第1节。

## 4. 引擎导入(UE5/Unity)
- 坐标换算: UE5 Location=({e['x']*100}, {-e['y']*100}, 0)cm Yaw={-e['rot']}°; Unity Position=({e['x']}, 0, {e['y']})m RotationY={-e['rot']}°; Scale恒为1。
- UE5: Static Mesh, Import Uniform Scale=1, 法线Import不重算, 切线MikkTSpace, Lightmap Coordinate Index=1, 碰撞UCX_SM_{e['id']}_00起编号。
- Unity: Scale Factor=1, Convert Units开, Generate Lightmap UVs关(已有UV1), 碰撞子物体COL_Box不渲染。
- 材质: 颜色/自发光sRGB, 法线线性Normal Map, 粗糙度线性关sRGB; 压缩BC7(PC)。
- 导入验收: 包围盒{L}x{Wd}x{Ht}m误差<=0.05m; 法线向外无翻面; UV1零重叠; LOD链齐全。

## 5. 验收
- 坐标({e['x']},{e['y']})旋转{e['rot']}°一米不差; 尺寸面数照第1节, 超预算减段数不改尺寸。
- 主图/子件图/材质包齐全, 来源标注齐全; 拓扑示意不得照描为真实布线。
"""

def do_element(args):
    m, e, map_dir = args
    edir = os.path.join(map_dir, "元素层", f"{e['id']}-{e['name']}")
    if os.path.exists(os.path.join(edir, "构建卡.md")):
        nj=sum(1 for r,_,fs in os.walk(edir) for x in fs if x.endswith((".jpg",".webp")))
        if nj >= 88: return e["id"], 0
    n = 0
    for kind in MAIN_KINDS:
        _p=os.path.join(edir, "主图", kind + ".jpg")
        if os.path.exists(_p) and os.path.getsize(_p)>5000: continue
        try: save(render(m, e, kind), _p); n += 1
        except Exception as ex: print("RENDER_FAIL", e["id"], kind, repr(ex), flush=True)
    subs = SUBPARTS.get(e["shape"], DEFAULT_SUB)
    for i, s in enumerate(subs):
        sdir = os.path.join(edir, "子件拆分", f"{i+1:02d}-{s}")
        for kind in SUB_KINDS:
            _p=os.path.join(sdir, kind + ".jpg")
            if os.path.exists(_p) and os.path.getsize(_p)>5000: continue
            try: save(render(m, e, kind, sub=s), _p); n += 1
            except Exception as ex: print("RENDER_FAIL", e["id"], s, kind, repr(ex), flush=True)
        with open(os.path.join(sdir, "参数卡.md"), "w") as f:
            f.write(f"# {e['id']} 子件参数卡 {i+1:02d}-{s}\n- 所属元素: {e['id']}-{e['name']}; 尺寸/坐标/面数见 ../../构建卡.md\n"
                    f"- 图纸: 01-05效果正/左/背/右前45/俯视 + 06-10白膜正/左/背/右前45/俯视 + 11拓扑布线图\n"
                    f"- 来源: 程序工程示意渲染单物件单视角, 非正交实拍非真实网格; 11拓扑示意无网格须重拓扑。\n"
                    f"- 工业参数: 原点子件底部中心; 单位米; LOD0/1/2=100%/50%/25%, 切换40/90/180m; 命名 SM_{e['id']}_{s}; 导出FBX/GLB Y向上。\n"
                    f"- 验收: 与主图爆炸拆解对应件轮廓偏差<=2%; 无文字无Logo(标识件除外)。\n")
    for i, (mn, mc, rough, metal) in enumerate(e["mats"]):
        mdir = os.path.join(edir, "材质PBR拆分", f"{i+1:02d}-{mn}")
        os.makedirs(mdir, exist_ok=True)
        for fn in ("颜色_Color.jpg","法线_Normal.jpg","粗糙度_Roughness.jpg","自发光_Emissive.jpg","材质说明.md"):
            src = os.path.join(map_dir, "_材质池", mn, fn); dst = os.path.join(mdir, fn)
            if not os.path.exists(dst):
                try: os.link(src, dst)
                except OSError:
                    import shutil; shutil.copy2(src, dst)
    with open(os.path.join(edir, "构建卡.md"), "w") as f: f.write(build_card(m, e))
    with open(os.path.join(edir, "来源清单.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["文件","来源","规格"])
        for kind in MAIN_KINDS: w.writerow([f"主图/{kind}.jpg","程序工程示意渲染","2048x1152"])
        for i,s in enumerate(subs):
            for kind in SUB_KINDS: w.writerow([f"子件拆分/{i+1:02d}-{s}/{kind}.jpg","程序工程示意渲染单物件单视角","2048x1152"])
        for i,(mn,_,_,_) in enumerate(e["mats"]):
            w.writerow([f"材质PBR拆分/{i+1:02d}-{mn}/四通道","程序派生非烘焙(硬链接材质池)","2048x2048"])
    return e["id"], n

def do_map(m):
    map_dir = os.path.join(OUT, m["mode"], m["name"])
    os.makedirs(map_dir, exist_ok=True)
    elems = build_catalog(m)
    pbr_pool(m, map_dir)
    # 设计原图/平面图引用(复制小文件说明, 不复制大图本体)
    src = os.path.join(ROOT, m["mode"], m["name"])
    with open(os.path.join(map_dir, "00-设计原图索引.md"), "w") as f:
        f.write(f"# {m['name']} 设计原图索引\n设计阶段原图与平面布局图在: {src}\n"
                + "\n".join(f"- {x}" for x in sorted(os.listdir(src))) + "\n")
    total_imgs = 0
    with ProcessPoolExecutor(max_workers=4) as ex:
        for eid, n in ex.map(do_element, [(m, e, map_dir) for e in elems], chunksize=2):
            total_imgs += n
            if int(eid[1:]) % 30 == 0: print(f"  {m['name']} {eid} done", flush=True)
    # 元素清单
    with open(os.path.join(map_dir, "元素清单.md"), "w") as f:
        f.write(f"# {m['name']} 元素清单({len(elems)}个)\n> 地图{m['size'][0]}x{m['size'][1]}m 原点西南角 x东y北 单位米; 坐标=元素中心; 旋转绕z轴。\n\n"
                "| 编号 | 元素 | 分区 | 尺寸(m) | 面数LOD0 | 碰撞 | 坐标 | 旋转 | 材质 |\n|---|---|---|---|---|---|---|---|---|\n")
        for e in elems:
            f.write(f"| {e['id']} | {e['name']} | {e['zone']} | {e['dims'][0]}x{e['dims'][1]}x{e['dims'][2]} | {e['faces']} | {e['coll']} | ({e['x']},{e['y']}) | {e['rot']}° | {'/'.join(x[0] for x in e['mats'])} |\n")
    with open(os.path.join(map_dir, "元素清单.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["编号","元素","类型","分区","长","宽","高","面数","碰撞","x","y","旋转","材质"])
        for e in elems: w.writerow([e["id"],e["name"],e["cat"],e["zone"],*e["dims"],e["faces"],e["coll"],e["x"],e["y"],e["rot"],"/".join(x[0] for x in e["mats"])])
    # 点位表
    pname = "据点部署载具点位表.md" if m["mode"]=="战场争夺" else "搜刮撤离渗透点位表.md"
    with open(os.path.join(map_dir, pname), "w") as f:
        f.write(f"# {m['name']} 点位表\n| 类型 | 名称 | 坐标 | 说明 |\n|---|---|---|---|\n")
        for t, nm, x, y, note in m["points"]:
            f.write(f"| {t} | {nm} | ({x},{y}) | {note} |\n")
        f.write("\n坐标为建议冻结值, 施工以元素清单坐标为准一米不差。\n")
    # 总施工说明
    with open(os.path.join(map_dir, "总施工说明.md"), "w") as f:
        f.write(f"""# {m['name']} 工程包总施工说明
- 模式: {m['mode']}; 地图{m['size'][0]}x{m['size'][1]}m; 元素{len(elems)}个, 每元素主图{len(MAIN_KINDS)}+子件5x{len(SUB_KINDS)}+材质PBR四通道(硬链接)+构建卡。
- 施工顺序: 照元素清单编号E001->{elems[-1]['id']}逐个放, 尺寸坐标旋转一字不改; 每元素照其构建卡照书步骤。
- 来源如实标注: 效果/白膜为程序工程示意渲染, 拓扑/UV示意非真实网格导出, PBR程序派生非烘焙; 正式模型须在DCC按构建卡数值建模、重拓扑、烘焙同名替换。
- 引擎导入: UE5 X=x*100 Y=-y*100 Z=z*100(cm) Yaw=-旋转; Unity X=x Y=z Z=y(m) RotationY=-旋转; Scale恒1。
- 性能: 全图LOD0总面数预算{sum(e['faces'] for e in elems)//10000}万面; LOD切换40/90/180m; 贴图2048流式加载BC7。
- 点位: 见{pname}。
""")
    # 查看版
    cards = []
    for e in elems:
        rel = f"元素层/{e['id']}-{e['name']}/主图/01-效果单体.jpg"
        cards.append(f'<figure><a href="{html.escape(rel)}"><img loading="lazy" src="{html.escape(rel)}"></a>'
                     f'<figcaption>{e["id"]} {html.escape(e["name"])}<br>{e["dims"][0]}x{e["dims"][1]}x{e["dims"][2]}m ({e["x"]},{e["y"]})</figcaption></figure>')
    with open(os.path.join(map_dir, "查看版.html"), "w") as f:
        f.write(f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>{m['name']} 工程包查看版</title>
<style>body{{background:#14181e;color:#e8ecf0;font-family:sans-serif;margin:24px}}h1{{font-size:26px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px}}figure{{margin:0;background:#1d232c;padding:10px;border-radius:10px}}
img{{width:100%;border-radius:6px}}figcaption{{font-size:14px;margin-top:8px;color:#c8d2de}}</style></head><body>
<h1>{m['mode']} · {m['name']} 工程包({len(elems)}元素)</h1>
<p>每元素: 主图{len(MAIN_KINDS)} + 子件5x{len(SUB_KINDS)} + 材质PBR四通道 + 构建卡。程序工程示意渲染, 拓扑/UV示意非真实网格, PBR程序派生非烘焙。</p>
<div class="grid">{''.join(cards)}</div></body></html>""")
    # 统计
    nfiles = sum(len(fs) for _,_,fs in os.walk(map_dir))
    nimgs = sum(1 for r,_,fs in os.walk(map_dir) for x in fs if x.lower().endswith((".jpg",".png",".webp")))
    print(f"{m['mode']}/{m['name']}: 元素{len(elems)} 新渲染{total_imgs} 图文件{nimgs} 总文件{nfiles}", flush=True)
    return len(elems), nimgs, nfiles

if __name__ == "__main__":
    sel = sys.argv[1] if len(sys.argv) > 1 else "all"
    for m in MAPS:
        if sel != "all" and sel not in m["name"] and sel != m["mode"]: continue
        print("开始", m["mode"], m["name"], flush=True)
        do_map(m)
    print("ALL DONE")
