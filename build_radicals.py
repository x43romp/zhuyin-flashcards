#!/usr/bin/env python3
# Build + validate the curated Kangxi-radical dataset for radicals.html.
# Validates every example character against Unihan kRSUnicode + kMandarin,
# and cross-checks radical stroke counts against the derived rad_strokes.json.
import zipfile, json, re, sys

Z = zipfile.ZipFile('/Users/romp/.hermes/cache/scratch/Unihan.zip')
def load(fname, field):
    d = {}
    for line in Z.read(fname).decode('utf-8').splitlines():
        if line.startswith('#'): continue
        p = line.split('\t')
        if len(p) >= 3 and p[1] == field: d[p[0]] = p[2]
    return d
rsu  = load('Unihan_IRGSources.txt', 'kRSUnicode')
tot  = load('Unihan_IRGSources.txt', 'kTotalStrokes')
mand = load('Unihan_Readings.txt', 'kMandarin')
dfn  = load('Unihan_Readings.txt', 'kDefinition')
STROKES = json.load(open('/Users/romp/.hermes/cache/scratch/rad_strokes.json'))

def first_rad(r):  # "85.7" -> 85 ; may be "35.6 66.6"
    return int(r.split()[0].split('.')[0])
def first_py(k):
    v = mand.get(k, '')
    return v.split()[0] if v else ''
def gloss(k, n=44):
    return dfn.get(k, '')[:n]

# ---- curated dataset -------------------------------------------------------
# n,K number; g glyph shown; py pinyin of radical char ("" if component-only);
# nm pedagogical name; mean English gloss; fam family id; st canonical strokes;
# var combining-form note; ex [(char,pinyin,gloss)]; tip confusion-buster.
R = []
def rad(n,g,py,nm,mean,fam,st,var='',ex=None,tip=''):
    R.append(dict(n=n,g=g,py=py,nm=nm,mean=mean,fam=fam,st=st,var=var,
                  ex=ex or [],tip=tip))

PB='people_body'; NA='nature'; PL='plants'; AN='animals'; FO='food'
TO='tools'; PL_='places'; MO='movement'; SP='speech'; MO_='money'; BA='basics'

# ---------- people & body ----------
rad(9,'人','rén','person','person, people',PB,2,'as a left-side component: 亻',
    [('你','nǐ','you'),('他','tā','he'),('住','zhù','to live')])
rad(10,'儿','ér','two legs','legs; son; a person (on foot)',PB,2,'',
    [('元','yuán','first; dollar'),('兄','xiōng','elder brother'),('光','guāng','light')])
rad(37,'大','dà','big','big, great',PB,3,'',
    [('天','tiān','sky'),('太','tài','very'),('夫','fū','man; husband')])
rad(33,'士','shì','scholar','scholar, warrior',PB,3,'',
    [('壯','zhuàng','strong'),('士','shì','scholar')])
rad(38,'女','nǚ','woman','woman',PB,3,'',
    [('好','hǎo','good'),('她','tā','she'),('媽','mā','mother')])
rad(39,'子','zǐ','child','child; seed',PB,3,'',
    [('字','zì','character'),('學','xué','to learn'),('孩','hái','child')])
rad(44,'尸','shī','corpse','corpse; body',PB,3,'',
    [('屋','wū','house'),('層','céng','story, layer'),('展','zhǎn','to unfold')])
rad(30,'口','kǒu','mouth','mouth',PB,3,'',
    [('合','hé','to close'),('吃','chī','to eat'),('唱','chàng','to sing')])
rad(128,'耳','ěr','ear','ear',PB,6,'',
    [('聞','wén','to hear'),('聊','liáo','to chat')])
rad(109,'目','mù','eye','eye',PB,5,'',
    [('眼','yǎn','eye'),('看','kàn','to look'),('眨','zhǎ','to blink')])
rad(64,'手','shǒu','hand','hand',PB,4,'as a left-side component: 扌 (hand radical)',
    [('打','dǎ','to hit'),('抬','tái','to lift')])
rad(61,'心','xīn','heart','heart, mind',PB,4,'as a left-side component: 忄',
    [('想','xiǎng','to think'),('快','kuài','fast')])
rad(104,'疒','','sickness','sickness, illness',PB,5,'only appears as the “sick” frame',
    [('病','bìng','illness'),('痛','tòng','pain'),('疾','jí','disease')],
    'Don’t confuse 疒 (illness) with 广 (building/shelter).')
rad(130,'肉','ròu','meat','meat, flesh',PB,6,'on the left side it is written 月 (“flesh moon”)',
    [('肌','jī','muscle'),('肺','fèi','lungs'),('腿','tuǐ','leg')],
    'Left-side 月 here is MEAT (肉月旁), not moon (74).')
rad(181,'頁','yè','head / page','head; page',PB,9,'',
    [('頂','dǐng','top'),('題','tí','title'),('順','shùn','obey')])
rad(147,'見','jiàn','see','to see',PB,7,'',
    [('觀','guān','to observe'),('覺','jué','to wake; feel'),('親','qīn','parent; intimate')])
rad(88,'父','fù','father','father',PB,4,'',
    [('爸','bà','dad')])
rad(113,'示','shì','spirit','spirit, altar; to show',PB,5,'as a left-side component: 礻 (“spirit” radical)',
    [('禮','lǐ','rites; ceremony'),('福','fú','fortune'),('神','shén','god; spirit')],
    'Left-side 礻 (113 示, spirit) looks like 衣’s variant 衤 (clothing) — do not mix them up.')

# ---------- nature & sky ----------
rad(72,'日','rì','sun','sun, day',NA,4,'',
    [('明','míng','bright'),('時','shí','time'),('晴','qíng','clear')])
rad(74,'月','yuè','moon','moon, month',NA,4,'',
    [('期','qī','period'),('朝','cháo','morning'),('朗','lǎng','clear')],
    'As a LEFT-side 月 this is often MEAT (130 肉), e.g. 肌 肺 肝.')
rad(86,'火','huǒ','fire','fire',NA,4,'at the bottom it becomes 灬 (“four-dot fire”)',
    [('烤','kǎo','to bake'),('熱','rè','hot')],
    '灬 at the bottom is FIRE, not water (e.g. 熱 煮 熬).')
rad(85,'水','shuǐ','water','water',NA,4,'on the left side it becomes 氵 (“three-dot water”)',
    [('海','hǎi','sea'),('漢','hàn','Chinese'),('湖','hú','lake')])
rad(15,'冫','','ice','ice; cold',NA,2,'the “two-dot water”',
    [('冷','lěng','cold'),('冬','dōng','winter'),('凍','dòng','to freeze')])
rad(32,'土','tǔ','earth','earth, soil',NA,3,'',
    [('城','chéng','city'),('坡','pō','slope'),('場','chǎng','field; playing field')])
rad(112,'石','shí','stone','stone',NA,5,'',
    [('研','yán','to grind'),('確','què','sure'),('碑','bēi','stone tablet')])
rad(46,'山','shān','mountain','mountain',NA,3,'',
    [('峰','fēng','peak'),('島','dǎo','island')])
rad(47,'川','chuān','river','river, stream',NA,3,'',
    [('州','zhōu','state')])
rad(173,'雨','yǔ','rain','rain',NA,8,'',
    [('雪','xuě','snow'),('雲','yún','cloud')])
rad(182,'風','fēng','wind','wind',NA,9,'',
    [('飄','piāo','to flutter')])
rad(84,'气','qì','steam','steam, gas',NA,4,'',
    [('氧','yǎng','oxygen')])
rad(36,'夕','xī','evening','evening, dusk',NA,3,'',
    [('夜','yè','night'),('外','wài','outside')])
rad(102,'田','tián','field','field',NA,5,'',
    [('男','nán','male'),('畫','huà','to draw')])
rad(106,'白','bái','white','white',NA,5,'',
    [('皆','jiē','all'),('皇','huáng','emperor')])

# ---------- plants ----------
rad(140,'艹','cǎo','grass','grass; plant',PL,3,'full form 艸 (cǎo) — “grass radical” 草字頭',
    [('花','huā','flower'),('菜','cài','vegetable'),('草','cǎo','grass')])
rad(75,'木','mù','tree','tree, wood',PL,4,'',
    [('林','lín','forest'),('桌','zhuō','table'),('森','sēn','dense forest')])
rad(118,'竹','zhú','bamboo','bamboo',PL,6,'',
    [('筆','bǐ','brush'),('箭','jiàn','arrow')])
rad(115,'禾','hé','grain','grain, cereal',PL,5,'',
    [('種','zhǒng','seed'),('稻','dào','rice'),('秋','qiū','autumn')])
rad(97,'瓜','guā','melon','melon, gourd',PL,5,'',
    [('瓣','bàn','petal'),('瓢','piáo','gourd ladle')])

# ---------- animals ----------
rad(93,'牛','niú','cow','cow, ox',AN,4,'',
    [('物','wù','thing'),('牧','mù','to herd')])
rad(123,'羊','yáng','sheep','sheep',AN,6,'',
    [('美','měi','beautiful'),('群','qún','group')])
rad(94,'犬','quǎn','dog','dog',AN,4,'on the left it becomes 犭 (“reverse-dog”)',
    [('獅','shī','lion'),('獨','dú','alone'),('狗','gǒu','dog')])
rad(187,'馬','mǎ','horse','horse',AN,10,'',
    [('騎','qí','to ride'),('駕','jià','to drive'),('驚','jīng','to frighten')])
rad(195,'魚','yú','fish','fish',AN,11,'',
    [('鮮','xiān','fresh'),('鯨','jīng','whale'),('鯉','lǐ','carp')])
rad(196,'鳥','niǎo','bird','bird',AN,11,'',
    [('鳴','míng','to cry'),('鴨','yā','duck'),('鵝','é','goose')])
rad(142,'虫','chóng','insect','insect, snake',AN,6,'',
    [('蜂','fēng','bee'),('蝶','dié','butterfly'),('蜜','mì','honey')])
rad(152,'豕','shǐ','pig','pig',AN,7,'also indexes 象 (elephant)',
    [('豬','zhū','pig'),('象','xiàng','elephant'),('豪','háo','heroic')])
rad(124,'羽','yǔ','feather','feather, wing',AN,6,'',
    [('翼','yì','wing'),('翅','chì','wing'),('翻','fān','to flip')])
rad(172,'隹','zhuī','short-tailed bird','short-tailed bird',AN,8,'',
    [('雙','shuāng','double'),('難','nán','difficult'),('雄','xióng','male; hero')])

# ---------- food & drink ----------
rad(184,'食','shí','eat','to eat; food',FO,9,'on the left it becomes 飠',
    [('飯','fàn','meal'),('館','guǎn','building'),('餅','bǐng','cake')])
rad(164,'酉','yǒu','wine','wine; brew',FO,7,'',
    [('酒','jiǔ','wine'),('醉','zuì','drunk'),('醋','cù','vinegar')])
rad(151,'豆','dòu','bean','bean, pea',FO,7,'',
    [('豉','chǐ','fermented beans')])
rad(119,'米','mǐ','rice','rice, grain',FO,6,'',
    [('粉','fěn','powder'),('糖','táng','sugar')])

# ---------- tools & objects ----------
rad(18,'刀','dāo','knife','knife',TO,2,'on the right it becomes 刂 (“knife”)',
    [('切','qiè','to cut'),('剛','gāng','hard'),('到','dào','to arrive')])
rad(19,'力','lì','power','power, strength',TO,2,'',
    [('加','jiā','to add'),('動','dòng','to move')])
rad(57,'弓','gōng','bow','bow',TO,3,'',
    [('張','zhāng','to stretch'),('引','yǐn','to pull')])
rad(111,'矢','shǐ','arrow','arrow',TO,5,'',
    [('知','zhī','to know'),('短','duǎn','short')])
rad(69,'斤','jīn','axe','axe; catty',TO,4,'',
    [('斬','zhǎn','to chop')])
rad(108,'皿','mǐn','dish','dish, vessel',TO,5,'',
    [('盆','pén','basin'),('盛','shèng','to fill')])
rad(62,'戈','gē','spear','spear, halberd',TO,4,'',
    [('戰','zhàn','war'),('我','wǒ','I, me')])
rad(120,'糸','mì','silk','silk, thread',TO,6,'on the left it becomes 糹 (“silk”)',
    [('紅','hóng','red'),('紙','zhǐ','paper'),('線','xiàn','thread')])
rad(159,'車','chē','cart','cart, vehicle',TO,7,'',
    [('輪','lún','wheel'),('輕','qīng','light'),('較','jiào','to compare')])
rad(137,'舟','zhōu','boat','boat',TO,6,'',
    [('船','chuán','ship'),('航','háng','to sail'),('艦','jiàn','warship')])
rad(145,'衣','yī','clothes','clothes',TO,6,'',
    [('被','bèi','quilt'),('衫','shān','shirt'),('襟','jīn','collar')],
    'Left-side 礻 (113 示, spirit) looks like 衣’s variant 衤 — don’t mix them up.')
rad(50,'巾','jīn','turban','turban, cloth',TO,3,'',
    [('帽','mào','hat')])

# ---------- buildings & places ----------
rad(40,'宀','','roof','roof; house',PL_,3,'the “roof” radical 寶蓋頭',
    [('家','jiā','home'),('安','ān','peace'),('寶','bǎo','treasure')])
rad(53,'广','yǎn','shelter','building; shelter',PL_,3,'the “dotted cliff” 广字頭',
    [('店','diàn','shop'),('床','chuáng','bed'),('府','fǔ','prefecture')],
    '广 (building) looks a lot like 疒 (illness) — 疒 has two extra dots inside.')
rad(169,'門','mén','gate','gate, door',PL_,8,'',
    [('開','kāi','to open'),('關','guān','to close; relation'),('閣','gé','pavilion; cabinet')])
rad(31,'囗','wéi','enclosure','enclosure, boundary',PL_,3,'the big “country” frame 国字框',
    [('國','guó','country'),('園','yuán','garden'),('圈','quān','circle')])
rad(27,'厂','hǎn','cliff','cliff; on a building',PL_,2,'the “cliff” 厂字頭',
    [('原','yuán','source'),('厚','hòu','thick')])
rad(170,'阜','fù','mound','mound, hill',PL_,8,'on the LEFT it is written 阝 (“left ear”)',
    [('陽','yáng','sun'),('院','yuàn','courtyard'),('際','jì','border')],
    'Left 阝 = 阜 (mound: 陽院際). Right 阝 = 邑 (city: 都鄉郡). Different radicals!')
rad(163,'邑','yì','city','city, town',PL_,7,'on the RIGHT it is written 阝 (“right ear”)',
    [('都','dōu','capital'),('鄉','xiāng','village'),('郡','jùn','county')],
    'Right 阝 = 邑 (city/place: 都鄉郡). Left 阝 = 阜 (mound: 陽院際).')
rad(63,'戶','hù','door','door, household',PL_,4,'',
    [('所','suǒ','place')])
rad(116,'穴','xué','cave','cave, hole',PL_,5,'',
    [('空','kōng','empty'),('窗','chuāng','window'),('穿','chuān','to pierce')])
rad(166,'里','lǐ','village','village; league; inner',PL_,7,'',
    [('野','yě','field; wilderness'),('量','liàng','quantity; to measure')])

# ---------- movement ----------
rad(162,'辶','chuò','walk','to walk; to move',MO,3,'full form 辵 (chuò) — “walk” 建之旁',
    [('道','dào','road'),('遠','yuǎn','far'),('邊','biān','side')])
rad(60,'彳','chì','step','step; left half of 行',MO,3,'the “double-person” 双人旁',
    [('從','cóng','to follow'),('很','hěn','very'),('得','dé','to get')])
rad(144,'行','xíng','walk','to walk; to go',MO,6,'',
    [('街','jiē','street'),('術','shù','art, skill')])
rad(156,'走','zǒu','run','to run; to walk',MO,7,'',
    [('起','qǐ','to rise'),('超','chāo','to exceed'),('越','yuè','to surpass')])
rad(157,'足','zú','foot','foot; sufficient',MO,7,'',
    [('路','lù','road'),('跑','pǎo','to run'),('跳','tiào','to jump')])
rad(77,'止','zhǐ','stop','to stop; foot',MO,4,'',
    [('步','bù','step'),('正','zhèng','correct'),('歲','suì','year')])
rad(117,'立','lì','stand','to stand',MO,5,'',
    [('站','zhàn','to stand'),('端','duān','end'),('童','tóng','child')])

# ---------- speech & mind ----------
rad(149,'言','yán','speech','speech, words',SP,7,'on the left it becomes 訁 (traditional) / 讠 (simplified)',
    [('說','shuō','to say'),('談','tán','to talk'),('議','yì','to discuss')])
rad(180,'音','yīn','sound','sound, tone',SP,9,'',
    [('響','xiǎng','sound; loud')])
rad(135,'舌','shé','tongue','tongue',SP,6,'',
    [('舒','shū','to unfold; comfortable'),('舔','tiǎn','to lick')])

# ---------- money & treasure ----------
rad(154,'貝','bèi','shell','shell; money',MO_,7,'',
    [('財','cái','wealth'),('買','mǎi','to buy'),('貴','guì','expensive')])
rad(167,'金','jīn','gold','gold, metal',MO_,8,'on the left it becomes 釒 (traditional) / 钅 (simplified)',
    [('銀','yín','silver'),('錢','qián','money'),('鐵','tiě','iron')])
rad(96,'玉','yù','jade','jade',MO_,5,'on the left it is written 王 (no dot) — “jade radical”',
    [('珠','zhū','pearl'),('理','lǐ','reason'),('現','xiàn','to appear')],
    'As a left-side 王 this is JADE (玉), not king.')

# ---------- basics & numbers ----------
rad(1,'一','yī','one','one',BA,1,'',
    [('三','sān','three'),('不','bù','not; no')])
rad(7,'二','èr','two','two',BA,2,'',
    [('五','wǔ','five'),('互','hù','mutually'),('井','jǐng','well')])
rad(24,'十','shí','ten','ten',BA,2,'',
    [('千','qiān','thousand')])
rad(12,'八','bā','eight','eight',BA,2,'',
    [('公','gōng','public'),('共','gòng','together')])
rad(29,'又','yòu','again','again; right hand',BA,2,'',
    [('受','shòu','to receive'),('取','qǔ','to take')])
rad(11,'入','rù','enter','to enter',BA,2,'',
    [('內','nèi','inside')])
rad(8,'亠','','lid','lid; “dot-and-line”',BA,2,'the 文字頭',
    [('京','jīng','capital'),('亮','liàng','bright')])
rad(20,'勹','','wrap','to wrap; “wrapping”',BA,2,'the 包字頭',
    [('包','bāo','to wrap'),('勿','wù','must not'),('匆','cōng','hurriedly')])
rad(25,'卜','bǔ','divine','to divine; to foretell',BA,2,'',
    [('占','zhàn','to divine'),('卦','guà','trigram')])
rad(26,'卩','jié','seal','seal; “seal” radical',BA,2,'the 单耳刀',
    [('印','yìn','to print'),('卻','què','still, but'),('卷','juǎn','scroll; to roll')])
rad(14,'冖','','cover','to cover; “bare crown” 秃寶蓋',BA,2,'',
    [('冠','guān','cap'),('冥','míng','dark')])
rad(59,'彡','shān','pattern','pattern, hair; “three strokes”',BA,3,'the 三撇兒',
    [('形','xíng','shape'),('影','yǐng','shadow'),('彩','cǎi','color')])

# ---- validation ------------------------------------------------------------
errors = []
for e in R:
    n = e['n']
    # stroke cross-check (informational)
    ds = STROKES.get(str(n))
    if ds is not None and ds != e['st']:
        print(f"  [stroke-note] radical {n} {e['g']}: canonical={e['st']} derived={ds}")
    for (c, py, m) in e['ex']:
        k = 'U+%04X' % ord(c)
        r = rsu.get(k)
        if not r:
            errors.append(f"rad {n} {e['g']}: example {c!r} not in Unihan")
            continue
        if first_rad(r) != n:
            errors.append(f"rad {n} {e['g']}: example {c!r} belongs to radical {first_rad(r)} (rsu={r})")
        actual = first_py(k)
        if actual and actual != py:
            errors.append(f"rad {n} {e['g']}: example {c!r} pinyin {py!r} != Unihan {actual!r} ({gloss(k,30)})")

print("\n==== ERRORS ====" if errors else "\n==== no errors ====")
for x in errors: print("  " + x)
print(f"\ntotal radicals: {len(R)}")
from collections import Counter
print("by family:", dict(Counter(e['fam'] for e in R)))

# candidate finder for radicals whose examples look weak
if '--find' in sys.argv:
    for target in sys.argv[sys.argv.index('--find')+1:]:
        tn = int(target)
        cands = [k for k,v in rsu.items() if v.split()[0].split('.')[0]==str(tn)]
        print(f"radical {tn} has {len(cands)} chars; sample:")
        for k in cands[:40]:
            print("   ", chr(int(k[2:],16)), first_py(k), gloss(k,28))

# ---- emit JS dataset -------------------------------------------------------
FAMS = [
 {"id":"people_body","label":"People & Body","zh":"人体"},
 {"id":"nature","label":"Nature & Sky","zh":"自然"},
 {"id":"plants","label":"Plants","zh":"植物"},
 {"id":"animals","label":"Animals","zh":"動物"},
 {"id":"food","label":"Food & Drink","zh":"食物"},
 {"id":"tools","label":"Tools & Objects","zh":"器物"},
 {"id":"places","label":"Buildings & Places","zh":"處所"},
 {"id":"movement","label":"Movement","zh":"行動"},
 {"id":"speech","label":"Speech & Mind","zh":"言心"},
 {"id":"money","label":"Money & Treasure","zh":"財寶"},
 {"id":"basics","label":"Basics & Numbers","zh":"基本"},
]
_deck = []
for _e in R:
    _deck.append({"n":_e["n"],"g":_e["g"],"py":_e["py"],"nm":_e["nm"],
        "mean":_e["mean"],"fam":_e["fam"],"st":_e["st"],"var":_e["var"],
        "ex":[{"c":_c,"py":_p,"m":_m} for (_c,_p,_m) in _e["ex"]],"tip":_e["tip"]})
_js = ("/* Radicals dataset — 99 curated Kangxi radicals, validated against "
       "Unihan kRSUnicode/kMandarin (2026-12). */\n")
_js += "const FAMS = " + json.dumps(FAMS, ensure_ascii=False) + ";\n"
_js += "const RAD_DECK = " + json.dumps(_deck, ensure_ascii=False) + ";\n"
open('/Users/romp/.hermes/cache/scratch/radicals_data.js','w',encoding='utf-8').write(_js)
print("wrote radicals_data.js:", len(_js), "bytes,", len(_deck), "radicals")
