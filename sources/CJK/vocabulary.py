# SPDX-License-Identifier: OFL-1.1
"""Arco CJK 0.160. Places, seasons, everyday life. Reuse centre lines, not scaled outlines."""
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from engineering import grain,road,water,person,silk,wood

def create(old):
    new={}
    def add(c,d):
        assert len(c)==1 and c not in new and c not in old,c
        new[c]=d
    def box(d,x,y,w,h):
        if len(d)==1:d=new[d] if d in new else old[d]
        p=SVGPathPen(None,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'))
        parse_path(d,TransformPen(p,Transform(w/100,0,0,h/100,x,y)))
        return p.getCommands()+' '
    def right(d,x=38):
        return box(d,x,0,100-x,100)
    def bottom(d,y=48):
        return box(d,0,y,100,100-y)
    def top(d,h=47):
        return box(d,0,0,100,h)
    yan='M11 7L27 22 M5 37H22V85L36 72 '
    speech=box('言',1,0,38,100)
    hand='M6 27H36 M22 5V88Q22 96 10 92 M5 62L35 48 '
    silkCN='M24 5L7 35L24 32 M34 20L7 63L34 56 M6 88L34 76 '
    silkJP=box(silk,1,0,85,100)
    walk='M7 8L22 23 M4 39H21V78 M5 92L21 78Q35 93 95 90 '

    lid='M45 5L54 16 M7 18H93 '
    you='M14 15H84Q77 67 6 94 M18 16Q40 77 94 93 '
    er='M38 5Q35 71 6 94 M61 5V79Q60 89 71 89H84Q93 89 93 70 '
    bamboo='M20 5L5 27 M15 14H46 M28 14L34 27 M63 5L49 26 M58 14H94 M73 14L82 26 '
    fang=lid+'M42 20Q42 69 7 94 M39 44H82Q81 76 74 91H54 '
    chisel='M92 7L55 16V52Q55 80 43 94 M55 39H96 M78 39V95 '
    ming='M8 92V10H92V92 M8 84H92 M8 34H92 M8 59H92 '
    def lr(c,l,r,x=41):
        left = box(l,-2,3,x+5,92) if l in ('日','口') else box(l,1,1,x-2,98)
        add(c,left+right(r,x+1))
    def tb(c,t,b,h=47):
        add(c,top(t,h)+bottom(b,h+2))
    def radical(c,d,r,x=38):
        add(c,d+right(r,x))
    roof='M50 6Q34 27 6 36 M50 6Q68 28 94 35 '
    heart='M6 30L3 55 M19 5V95 M27 26L34 42 '
    ice='M8 11L26 27 M7 89L28 50 '
    ground='M6 32H33 M20 6V74 M5 81L37 68 '
    steps='M31 5L7 29 M34 28Q24 47 5 61 M23 45V95 '
    grass='M5 15H95 M30 5V27 M70 5V27 '
    # Weather and calendar
    add('云','M16 14H84 M6 42H94 M43 43L13 87L83 78 M64 58L93 94')
    add('雨','M5 11H95 M10 94V31H90V86Q90 96 74 91 M50 11V90 M22 45L36 54 M22 66L36 75 M62 45L76 54 M62 66L76 75')
    rain='M16 8H84 M6 37V20H94V37 M50 8V48 M18 30L36 32 M18 42L36 44 M64 30L82 32 M64 42L82 44 '
    add('雲',rain+'M20 55H80 M5 68H95 M43 68L23 92L79 87 M65 75L89 95')
    add('雪',rain+'M17 55H83V95 M19 72H83 M14 90H83')
    add('雷',rain+box('田',2,48,96,50))
    add('春','M15 16H85 M12 30H88 M5 44H95 M47 5Q42 47 5 67 M62 31Q73 51 95 64 M26 95V58H74V95 M26 74H74 M26 90H74')
    add('夏','M6 8H94 M49 8L43 19 M21 55V19H79V55H21 M21 31H79 M21 43H79 M41 55Q30 69 8 77 M33 65H76Q53 89 9 95 M30 69Q53 88 93 94')
    radical('秋',grain,'火',41)
    winter='M33 5Q28 21 9 34 M28 14H76Q55 48 5 60 M22 24Q49 50 95 57 '
    add('冬',winter+'M36 58L61 70 M25 78L68 95')
    radical('清',water,'青',32)
    radical('請',speech,'青',40)
    radical('请',yan,'青',36)
    lr('晴','日','青',36)
    lr('暗','日','音',35)
    lr('精','米','青',41)
    lr('映','日','央',37)
    lr('晓','日','M42 5Q51 49 90 45L94 31 M9 22L83 10 M75 17Q49 45 12 49 M6 58H94 M39 58Q39 83 7 94 M64 58V86Q64 94 88 90L94 77',37)
    tb('景','日','京',39)
    radical('涼',water,'京',31)
    radical('凉',ice,'京',31)
    add('暖',box('日',-2,3,39,92)+'M89 6L40 13 M42 21L50 31 M60 18L66 28 M88 15L78 31 M40 36H89 M34 49H96 M57 36Q53 73 30 92 M53 61H85Q78 85 48 95 M52 64Q64 86 95 94')
    add('昼','M7 56Q19 41 19 10H81V30H19 M62 30Q75 50 94 55 M27 78V46H73V78H27 M27 62H73 M6 92H94')
    add('暮',grass+'M22 51V27H78V51H22 M22 39H78 M6 61H94 M45 51Q31 72 5 78 M62 61Q78 73 95 77 M24 95V70H76V95 M24 81H76 M24 92H76')
    # Land and vegetation
    add('川','M21 7V45Q21 75 7 93 M49 13V84 M82 6V94')
    add('石','M6 14H94 M39 14Q32 47 5 66 M27 94V46H86V94 M27 86H86')
    tb('岩','山','石',39)
    add('谷','M33 7L11 29 M64 7L88 27 M6 58Q34 47 50 24Q67 44 94 56 M23 94V57H78V94 M23 87H78')
    add('古','M6 28H94 M50 5V52 M19 94V52H81V94 M19 85H81')
    lr('胡','古','月',52)
    radical('湖',water,'胡',29)
    radical('河',water,'可',32)
    add('泉',top('白',49)+'M49 44V88Q49 96 33 92 M9 56H37Q28 80 6 89 M85 50L60 66 M50 51Q66 79 94 88')
    add('竹','M22 6Q18 30 5 46 M15 25H45 M30 25V91 M64 6Q60 28 46 43 M57 25H95 M78 25V87Q78 95 61 91')
    radical('林',box(wood,0,0,122,100),'木',46)
    add('森',box('木',7,0,86,52)+box(wood,0,47,122,54)+box('木',46,47,54,54))
    radical('村',wood,'寸',38)
    radical('板',wood,'反',37)
    radical('松',wood,'公',37)
    radical('柱',wood,'主',38)
    radical('相',box(wood,0,0,120,100),'目',42)
    tb('想','相','心',60)
    add('箱',bamboo+bottom('相',29))
    add('草',grass+bottom('早',25))
    add('花',grass+bottom('化',27))
    add('苗',grass+bottom('田',25))
    add('茶',grass+box('人',-1,24,102,39)+'M20 64H80 M50 49V94 M32 72L12 89 M68 72L88 89')
    add('采','M86 6L14 17 M18 26L28 42 M42 21L51 39 M82 19L68 42 '+bottom('木',39))
    add('菜',grass+bottom('采',26))
    add('种',grain+right('中',41))
    add('里','M16 51V9H84V51H16 M16 30H84 M50 9V90 M13 69H87 M5 90H95')
    radical('理','M5 15H36 M20 15V75 M7 42H34 M4 81L36 70 ','里',36)
    radical('埋',ground,'里',36)
    tb('童','立','里',39)
    add('丁','M6 14H94 M55 14V85Q55 94 32 89')
    lr('町','田','丁',50)
    add('各',winter+box('口',13,49,74,50))
    add('路','M8 34V10H36V34H8 M24 34V80 M24 54H37 M9 49V85 M4 88L41 75 '+right('各',40))
    add('客','M44 5L54 13 M8 31V15H92V31 '+bottom('各',20))
    radical('洛',water,'各',32)
    radical('坊',ground,'方',38)
    radical('坪',ground,'平',36)
    radical('往',steps,'主',35)
    # People and daily life
    add('女','M44 5L22 56Q61 65 91 93 M75 26Q73 83 11 94 M5 32H95')
    tb('男','田','力',51)
    add('兄',box('口',6,-1,88,54)+bottom(er,43))
    add('弟','M26 5L36 18 M74 5L64 18 M12 21H83V42H17L12 62H89L85 85L71 88 M52 22V95 M50 62Q31 83 6 91')
    add('夫','M15 27H85 M5 51H95 M50 5Q52 72 6 94 M53 51Q66 82 94 93')
    add('太',old['大']+' M42 72L57 91')
    add('犬',old['大']+' M68 8L80 20')
    add('猫','M8 11Q43 27 33 82Q30 98 13 89 M34 6Q22 29 5 41 M32 41Q25 59 5 73 '+right('苗',39))
    add('牛','M30 10L11 41 M24 23H87 M6 56H94 M51 6V95')
    add('羊','M24 6L34 23 M75 6L65 23 M12 25H88 M16 46H84 M5 69H95 M50 25V95')
    add('父','M35 6L8 32 M63 6L91 30 M76 36Q59 75 6 94 M23 36Q42 80 94 93')
    add('母','M17 76L26 13H80L74 87Q73 98 56 91 M6 45H95 M16 76H92 M44 22L57 34 M41 54L55 67')
    girl='M23 5L8 56L39 78 M34 25Q35 75 5 94 M4 31H39 '
    radical('姉',girl,'市',40)
    radical('姐',girl,'M18 88V12H81V88 M18 36H81 M18 62H81 M5 88H95',40)
    add('未','M13 25H87 M5 49H95 M50 5V95 M47 49Q30 74 5 88 M53 49Q70 74 95 88')
    radical('妹',girl,'未',40)
    radical('姓',girl,'生',40)
    add('马','M15 12H76L69 48 M27 22L19 48H90L84 86Q83 96 63 91 M6 70H69')
    radical('妈',girl,'马',40)
    lr('吗','口','马',36)
    add('它','M44 5L55 15 M9 36V18H91V36 M26 34V81Q26 90 40 90H74Q86 90 86 72 M27 63L77 43')
    add('也','M5 46L86 24V56Q86 66 73 62 M50 6V73 M23 20V80Q23 90 35 90H81Q92 90 92 72')
    radical('她',girl,'也',40)
    radical('他',person,'也',33)
    radical('何',person,'可',33)
    radical('和',grain,'口',42)
    add('来','M13 18H87 M50 5V95 M21 25L33 41 M79 24L66 41 M6 48H94 M48 48Q31 76 6 90 M52 48Q71 77 94 89')
    add('去',top('土',62)+'M44 53L16 88L83 82 M67 63L91 94')
    add('耳','M7 12H93 M25 12V81 M72 12V95 M25 33H72 M25 55H72 M6 84L94 73')
    add('最',top('日',42)+bottom('取',41))
    add('看','M83 6L18 13 M12 24H89 M5 37H95 M47 11Q37 50 6 68 M29 95V47H81V95 M29 62H81 M29 77H81 M29 91H81')
    add('听',box('口',1,1,39,98)+chisel)
    add('问',old['门']+' M32 76V39H69V76 M32 70H69')
    add('聞',old['門']+box('耳',17,45,65,52))
    add('家','M45 5L54 13 M8 30V15H92V30 M21 33H79 M47 33Q31 47 8 52 M37 42Q65 67 52 90Q49 96 34 92 M44 51Q30 66 8 72 M52 64Q31 84 7 91 M84 44L58 61 M53 50Q69 78 94 87')
    add('园','M10 95V9H90V95 M10 89H90 '+box('元',18,18,64,62))
    add('室','M44 5L54 14 M8 30V16H92V30 M20 32H80 M45 32L23 55L75 51 M64 41L82 60 M50 54V89 M14 70H86 M6 90H94')
    add('寺','M15 19H85 M50 5V37 M6 37H94 M8 55H92 M67 38V86Q67 96 50 91 M25 66L39 81')
    radical('持',hand,'寺',37)
    radical('待',steps,'寺',37)
    radical('詩',speech,'寺',39)
    radical('诗',yan,'寺',35)
    radical('特','M12 14L6 44 M10 29H37 M25 6V95 M5 70L39 54 ','寺',40)
    add('等',bamboo+bottom('寺',28))
    radical('訪',speech,'方',39)
    radical('访',yan,'方',36)
    radical('評',speech,'平',39)
    radical('评',yan,'平',36)
    radical('押',hand,'M13 67V10H87V67H13 M13 38H87 M50 10V95',37)
    radical('按',hand,'安',37)
    radical('拉',hand,'立',37)
    add('包','M30 5Q22 30 5 44 M25 18H87L83 67L71 70 M24 37H64V58H24 M24 37V80Q24 91 36 91H82Q93 91 94 76')
    radical('抱',hand,'包',38)
    radical('泡',water,'包',32)
    radical('泳',water,'M40 6L61 18 M17 33H49V86Q49 96 31 90 M5 49H33Q28 74 4 87 M87 28L56 52 M49 34Q61 74 96 85',33)
    radical('紅',silkJP,'工',39)
    radical('红',silkCN,'工',36)
    add('旧','M14 7V94 '+right('日',23))
    add('問',old['門']+box('口',17,43,65,49))
    add('别','M10 35V9H50V35H10 M5 54H51L47 91L33 92 M26 35Q26 75 5 94 M68 16V72 M88 5V88Q88 96 69 92')
    add('道',walk+'M39 6L46 18 M82 6L74 18 M28 20H95 M60 20L55 32 M36 76V32H85V76H36 M36 46H85 M36 61H85')
    side='M8 95V10H32L21 36Q47 75 16 70 '
    lr('価','M81 5Q62 28 11 49 M54 29V95','M6 12H94 M12 94V35H88V94 M12 85H88 M38 12V85 M62 12V85',32)
    radical('阳',side,'日',31)
    add('陽',side+box('日',30,1,67,42)+'M31 46H96 M51 46Q44 62 29 69 M44 59H90L84 91L70 93 M59 59Q53 76 32 86 M75 59Q68 83 52 95')
    add('书','M13 25H73L70 52 M5 52H91L87 84L70 87 M39 6V95 M77 6L90 17')
    add('树',wood+'M38 26H61Q58 67 34 91 M39 39L62 79 M64 29H96 M85 5V88Q85 97 70 92 M67 44L74 62')
    add('房','M48 5L57 13 M6 94Q17 77 17 42V17H87V37H17 '+box('方',15,38,83,60))
    radical('洋',water,'羊',32)
    record='M15 10H80V38 M22 24H80 M5 39H95 M50 39V87Q50 96 27 91 M13 50L31 64 M5 86L42 68 M88 50L68 65 M50 47Q64 78 96 88'
    radical('緑',silkJP,record,39)
    radical('绿',silkCN,record,36)
    return new

examples = [
    "天気　晴れ　雨　雲　雪　雷　春夏秋冬　涼しい　昼　夕暮れ　太陽　緑茶",
    "天气　晴天　多云　小雨　大雪　雷雨　清凉　温暖　春夏秋冬",
    "清水　写真　風景　夜景　明暗　映画　精度　夜明け",
    "风景　春晓　太阳　绿茶　明暗　精度　映像　请确认",
    "山川　岩石　谷川　森林　竹林　松林　湖水　温泉　古い町",
    "山谷　河流　湖水　西湖　胡同　森林　村子　石板　柱子",
    "草花　苗木　紅葉　日本茶　青菜",
    "红茶　采茶　白菜　种子　花园　树苗　书包　洛阳　海洋",
    "理想　写真　入力　相手　箱　里山　埋める　童話",
    "一丁目　町内　各地　道路　客室　都心　工房　坊主　坪　往来",
    "男女　兄弟　姉妹　父母　夫　太い　犬　猫　牛　羊",
    "姐姐　妹妹　姓名　妈妈　你好吗　马　它　她　他　也",
    "未来　何時　平和　来年　去年　耳　最新　新聞　家　寺",
    "看见　听见　请问　家里　等一下　特别　诗人　访问",
    "持つ　待つ　詩　特別　訪問　評価　押す　抱く　水泳",
    "评分　按下　拉手　包子　泡茶　新旧　申請",
]
