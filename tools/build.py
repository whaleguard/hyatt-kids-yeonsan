#!/usr/bin/env python3
"""화면 파일(.html)을 만드는 도구. 글을 고치면 `python3 tools/build.py`를 돌리고 만들어진 파일까지 함께 올린다."""
import json, pathlib, html, hashlib
R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R/'data.json').read_text())
V = hashlib.sha1(b''.join((R/f).read_bytes() for f in ('css/site.css','js/store.js','js/app.js','data.json'))).hexdigest()[:8]
won = lambda n: f'{n:,}원'
PG = [('swim','수영과 식사'),('snack','수영과 간식'),('pool','물놀이 DAY'),('birthday','어린이집 생일잔치'),('wedding','미니웨딩'),('fashion','나도 패션왕'),('magic','꼬마 마술학교'),('graduation','호텔 졸업식')]
MENU = [('about','소개',[('about','시설과 단독 이용'),('floor3','3층 놀이터')]),
 ('programs','프로그램',PG),('meal','식사',[]),
 ('guide','이용 안내',[('guide#time','시간표'),('guide#fee','요금'),('guide#bring','준비물'),('guide#rain','비 오는 날'),('guide#qa','자주 묻는 질문'),('benefits','회원 혜택'),('reviews','이용 후기')]),
 ('booking','예약',[]),('way','오시는 길',[])]
href = lambda k: (k.split('#')[0]+'.html'+('#'+k.split('#')[1] if '#' in k else ''))
def img(n, alt, cls='fx', lazy=True): return f'<img class="{cls}" src="img/{n}.jpg" alt="{alt}"'+(' loading="lazy"' if lazy else '')+'>'
def vid(n, alt, poster=None): return f'<video class="fx" data-v muted loop playsinline preload="none" poster="img/{poster or n+"-p"}.jpg" src="img/{n}.mp4" aria-label="{alt}"></video>'
def head(me):
    s = '<header><a class="logo" href="index.html">키즈 연산</a><nav id="nv">'
    for k, n, sub in MENU:
        on = k == me or any(x[0].split('#')[0] == me for x in sub)
        s += f'<div><a href="{href(k)}"{" aria-current=page" if on else ""}>{n}</a>'
        if sub: s += '<div class="sub">'+''.join(f'<a href="{href(a)}">{b}</a>' for a,b in sub)+'</div>'
        s += '</div>'
    return s+'<div class="r" id="who"><a href="login.html">로그인</a><a href="join.html">회원가입</a></div></nav><button id="mb" type="button" aria-label="메뉴" aria-expanded="false" aria-controls="nv"><i></i><i></i><i></i></button></header>'
FOOT = '''<footer><b>키즈 연산</b><div><p>주식회사 고래등 | 대표이사 최진희(CFO), 진우재(CEO) | 사업자등록번호 181-87-02614 | 통신판매업신고 제2022-서울강서-0848호</p><p>서울특별시 강서구 마곡중앙1로 10, 8층 809호(마곡동, 한일노벨리아)</p><p>전화 <a href="tel:1551-1649">1551-1649</a> | 이메일 <a href="mailto:whaleno1@naver.com">whaleno1@naver.com</a></p></div><ul><li><a href="about.html">소개</a></li><li><a href="programs.html">프로그램</a></li><li><a href="meal.html">식사</a></li><li><a href="guide.html">이용 안내</a></li><li><a href="booking.html">예약</a></li><li><a href="way.html">오시는 길</a></li><li><a href="terms.html">이용약관</a></li><li><a href="privacy.html"><strong>개인정보 처리방침</strong></a></li><li><a href="admin.html">관리자</a></li></ul></footer>'''
def page(k, title, body, desc='', cls='', foot=True):
    t = '키즈 연산' if k == 'index' else f'{title} | 키즈 연산'
    (R/f'{k}.html').write_text(f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><script>if(location.hostname.endsWith("github.io"))location.replace("https://kids.busanon.com/"+location.pathname.split("/").pop()+location.search+location.hash)</script><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{t}</title><meta name="description" content="{desc or title}"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap"><link rel="stylesheet" href="css/site.css?{V}"></head><body data-p="{k}" class="{cls}">
{head(k)}
<main>{body}</main>
{FOOT if foot else ''}
<script src="js/store.js?{V}"></script><script>window.VER="{V}"</script><script src="js/app.js?{V}"></script></body></html>
''')
def ban(media, h, p, tag='h1', cls='', extra=''): return f'<section class="ban {cls}">{media}<div class="t"><{tag}>{h}</{tag}><p>{p}</p>{extra}</div></section>'
def foods(h='h2'):  # 식사 세 가지: 하나는 화면 너비로, 둘은 나란히
    f = lambda n,i,t,alt,d='': f'<figure class="f{n}">{img(i,alt)}<figcaption><b>{n}</b>{t}{d}</figcaption></figure>'
    return '<section class="foods">'+f(1,'m-dosirak','한식 도시락','밥과 불고기, 달걀말이, 과일이 담긴 한식 도시락')+f(2,'m-gimbap','김밥과 우동','김밥 한 접시와 따뜻한 우동')+f(3,'m-sand','샌드위치와 음료','샌드위치와 우유, 주스','<small>우유나 주스</small>')+'</section>'
def snacks(h, p): return f'<section class="s"><h2>{h}</h2><p class="lead">{p}</p><ul class="snk">'+''.join(f'<li>{img(x["i"],x["n"])}<b>{x["n"]}</b>{won(x["p"]) if x["p"] else "금액 상담"}</li>' for x in D['snack'])+'</ul></section>'
def sum4(*a): return '<dl class="sum4">'+''.join(f'<div><dt>{x}</dt><dd>{y}</dd></div>' for x,y in a)+'</dl>'
def flow(h, p, st): return f'<section class="s flow"><div class="stk"><h2>{h}</h2><p>{p}</p></div><ol class="steps">'+''.join(f'<li><time>{t}</time><div><b>{b}</b><p>{d}</p></div>'+(f'<figure>{img(*i)}</figure>' if i else '')+'</li>' for t,b,d,i in st)+'</ol></section>'
def play(h, media, li, cls=''): return f'<section class="s up"><h2>{h}</h2><div class="play {cls}"><figure>{media}</figure><ul>'+''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in li)+'</ul></div></section>'
def side(h, p, media, cls='', extra=''): return f'<section class="s up side {cls}"><div><h2>{h}</h2>{"".join(f"<p>{x}</p>" for x in p)}{extra}</div><figure>{media}</figure></section>'
def tri(*c): return '<section class="s up"><div class="tri">'+''.join(f'<div><h3>{h}</h3>'+('<ul>'+''.join(f'<li>{x}</li>' for x in b)+'</ul>' if isinstance(b,list) else f'<p>{b}</p>')+'</div>' for h,b in c)+'</div></section>'
def qa(l, h='자주 묻는 질문', id=''): return f'<section class="s up qa"{f' id="{id}"' if id else ""}><h2>{h}</h2><div class="q">'+''.join(f'<details{" open" if i==0 else ""}><summary>{a}</summary><p>{b}</p></details>' for i,(a,b) in enumerate(l))+'</div></section>'
TH = {'snack':'towel','pool':'pool','swim':'hero-p','birthday':'bday-p','wedding':'wedding','fashion':'fashion','magic':'magic','graduation':'grad'}
def more(ks): N=dict(PG); return '<section class="s up"><h2>함께하면 좋은 다른 프로그램</h2><div class="more">'+''.join(f'<a href="{k}.html">{img(TH[k],N[k])}<b>{N[k]}</b></a>' for k in ks)+'</div></section>'
def go(h, prog='', pack=''):
    q = '&'.join(x for x in (f'prog={prog}' if prog else '', f'pack={pack}' if pack else '') if x)
    return f'<section class="go"><h2>{h}</h2><a class="btn" href="booking.html{"?"+q if q else ""}">날짜 고르기</a></section>'
PK = {p['k']: p for p in D['pack']}
price = lambda p: won(p['p']) if p['p'] else '금액 상담'
P39, P29, PSW, PSN = price(PK['pool']), price(PK['in']), price(PK['swim']), price(PK['snack'])

# ───────── 메인
T = '''<div class="hero" id="hero"></div>
<template id="t1"><div class="full"><video data-v muted loop playsinline preload="none" poster="img/h1.jpg" src="img/h1.mp4" aria-label="루프탑 수영장에서 크게 웃으며 노는 유치원 아이들"></video><div class="t"><h1>오늘은<br>우리 반<br class="br"> 수영장</h1><p>외부인 없이,<br class="br"> 한 타임에 한 팀만</p><a class="btn" href="booking.html">날짜 보기</a></div></div></template>
<template id="t2"><div class="full"><video data-v muted loop playsinline preload="none" poster="img/h2.jpg" src="img/h2.mp4" aria-label="하늘에서 본 넓은 루프탑 수영장에 한 반 아이들만 있는 모습"></video><div class="t"><h1>외부인<br class="br"> 0명</h1><p>이 시간, 이 수영장은<br class="br"> 우리 아이들만 씁니다</p><a class="btn" href="booking.html">날짜 보기</a></div></div></template>
<template id="t3"><div class="mag"><div class="t"><h1>수영장을<br>통째로<br>빌렸어요</h1><p>외부인 없이 우리 원만,<br>점심도 풀 옆에서</p><a class="btn" href="booking.html">날짜 보기</a></div><div class="p"><img class="a" src="img/h3a.jpg" alt="선생님과 손잡고 수영장으로 걸어가는 아이들"><img class="b" src="img/h3b.jpg" alt="수건을 두르고 주먹밥을 먹는 아이"><img class="c" src="img/h3c.jpg" alt="물 위의 비치볼"></div></div></template>
<script>(()=>{let q=+new URLSearchParams(location.search).get('h'),n=1;try{const l=+localStorage.getItem('kh');n=l?[1,2,3].filter(x=>x!==l)[Math.random()*2|0]:1;if(!(q>=1&&q<=3))localStorage.setItem('kh',n)}catch(e){}if(q>=1&&q<=3)n=q;const h=document.getElementById('hero');h.dataset.h=n;document.body.classList.add('h'+n);h.append(document.getElementById('t'+n).content.cloneNode(true))})()</script>'''
OPT = '<option value="">아직 못 정했어요</option>'+''.join(f'<option>{g["n"]}</option>' for g in D['prog'])
OPT = OPT.replace('</option><option>', '</option><option>수영과 식사</option><option>수영과 간식</option><option>', 1)
HOMEQA = [('물놀이 때 다른 손님도 같이 쓰나요?','아니요. 한 타임에 한 기관만 받습니다. 그 시간에는 수영장과 7층 연회장을 우리 아이들과 선생님만 씁니다.'),
 ('비가 오면 어떻게 하나요?',f'물놀이를 하기 어려운 날에는 실내 DAY로 바꾸거나 다른 날로 옮깁니다. 실내 DAY로 바꾸면 요금도 {P29}으로 바뀝니다.'),
 ('선생님 요금도 있나요?','요금은 어린이 수로 계산합니다. 선생님 식사가 필요하면 예약 메모에 인원을 적어 주세요. 금액을 따로 알려 드립니다.'),
 ('적은 인원도 예약되나요?','어린이 40명까지 한 타임을 씁니다. 인원이 적어도 다른 기관과 섞지 않습니다.')]
page('index','키즈 연산', T+f'''
<form class="find" id="find" action="booking.html"><label>날짜<input type="date" name="date"></label><label>어린이 수<input type="number" name="kids" min="1" max="40" placeholder="예: 24" inputmode="numeric"></label><label>프로그램<select name="prog">{OPT}</select></label><button class="btn">자리 확인</button></form>
<section class="s intro"><div><h2>한 타임에 한 팀,<br>우리 아이들만 씁니다</h2><ul class="nums"><li><b>40명까지</b>한 타임 어린이</li><li><b>하루 3타임</b>오전 둘, 오후 하나</li><li><b>평일</b>월요일부터 금요일</li></ul><p>유치원, 어린이집, 학원이 호텔 루프탑 수영장과 7층 연회장을 통째로 빌려 쓰는 하루입니다. 물놀이가 끝나면 호텔 주방에서 만든 도시락이 수영장 옆으로 올라옵니다.</p><p style="margin-top:24px"><a class="btn w" href="about.html">시설 둘러보기</a></p></div><figure>{img('poolwide','아무도 없는 넓은 루프탑 수영장과 도시 하늘')}</figure></section>
{ban(vid('lunch','풀 옆에 앉아 도시락을 먹는 아이들'),'놀고 나면<br>더 맛있는 점심','물에서 나와 바로 옆자리에서 먹습니다','h2','','<a class="btn" href="meal.html">식사 자세히 보기</a>')}
{foods()}
{snacks('간식도 골라 보세요','수영과 식사를 예약할 때 더할 수 있습니다. 어린이 한 명 금액입니다.')}
<section class="s up"><h2>프로그램</h2><div class="pg">'''+''.join(f'<a href="{k}.html"><figure>{m}</figure><div><h3>{n}</h3><p>{d}</p></div></a>' for k,n,m,d in [
 ('swim','수영과 식사',vid('hero','물놀이하고 풀 옆에서 점심을 먹는 아이들'),f'60분 동안 물에서 놀고, 고른 점심을 풀 옆에서 먹고 돌아갑니다. 어린이 한 명 {PSW}.'),
 ('birthday','어린이집 생일잔치',img('bday-p','고깔을 쓰고 케이크 앞에 모인 아이들'),'이달의 생일 친구들을 한자리에서 축하합니다.'),
 ('wedding','미니웨딩',img('wedding','꽃길을 걷는 꼬마 신랑과 신부'),'드레스와 턱시도를 입고 친구들이 만든 꽃길을 걷습니다. 예식이 끝나면 그 자리에서 점심을 먹습니다.'),
 ('fashion','나도 패션왕',img('fashion','런웨이를 걷는 아이'),'옷도 역할도 아이가 직접 고릅니다. 음악이 나오면 런웨이로 나갑니다.'),
 ('magic','꼬마 마술학교',img('magic','마술 지팡이를 든 아이들'),'보고, 배우고, 친구 앞에서 해 봅니다.'),
 ('graduation','호텔 졸업식',img('grad','졸업장을 든 아이들'),'학사모를 쓰고 한 명씩 단상에 오릅니다.')])+f'''</div></section>
<section class="s up side"><div><h2>하루를 꽉 채우려면<br>물놀이 DAY</h2><p>물놀이와 점심에 미니웨딩, 생일잔치, 마술학교 같은 7층 프로그램 하나를 더합니다. 어린이 한 명 {P39}입니다.</p><p><a class="btn w" href="pool.html">물놀이 DAY 보기</a></p></div><figure>{vid('pool','루프탑 수영장에서 물놀이하는 아이들')}</figure></section>
<section class="s up side l"><div><h2>두 시간이면<br>수영과 간식</h2><p>물놀이 60분을 하고 풀 옆에서 간식을 먹고 돌아갑니다. 어린이 한 명 {PSN}입니다.</p><p><a class="btn w" href="snack.html">수영과 간식 보기</a></p></div><figure>{img('towel','수건을 두르고 간식을 먹는 아이들')}</figure></section>
<section class="s day"><div><h2>하루 일정</h2><ol class="line">'''+''.join(f'<li><b>{a}</b>{b}</li>' for a,b in D['slot']['A']['sw']['l'])+f'''</ol><p class="cap">1타임 수영과 식사의 순서입니다. <a href="swim.html">2타임과 3타임 보기</a></p></div><div><h2>요금</h2><div class="won w4"><div><b>{PSW}</b>수영과 식사</div><div><b>{PSN}</b>수영과 간식</div><div><b>{P39}</b>물놀이 DAY</div><div><b>{P29}</b>실내 DAY</div></div><p class="cap">어린이 한 명 금액입니다. <a href="guide.html#fee">들어 있는 것 보기</a></p></div></section>
{ban(img('sand','실내 모래놀이터에서 노는 아이들'),'3층 놀이터','모래놀이터부터 어린이 운전면허까지, 여섯 구역을 준비하고 있습니다','h2','','<a class="btn" href="floor3.html">구역 보기</a>')}
<section class="s"><div class="intro" style="align-items:center"><div><h2>유치원과 어린이집은<br>회원으로 가입하세요</h2><p class="lead">가입하면 호텔 객실 예약 할인 쿠폰을 바로 드리고, 이용을 마칠 때마다 포인트가 쌓입니다. 쌓인 포인트는 다음 예약에서 돈처럼 씁니다.</p><p style="margin-top:26px;display:flex;gap:10px;flex-wrap:wrap"><a class="btn" href="join.html">회원가입</a><a class="btn w" href="benefits.html">혜택 보기</a></p></div><figure>{img('poolside','풀 옆 식탁에 둘러앉은 선생님과 아이들')}</figure></div></section>
{qa(HOMEQA)}
<section class="s up"><h2>오시는 길</h2><p class="lead">부산 연제구 중앙대로 1121. 지하철 연산역에서 걸어서 옵니다.</p><iframe class="map" title="지도" loading="lazy" src="https://maps.google.com/maps?q=%EB%B6%80%EC%82%B0%20%EC%97%B0%EC%A0%9C%EA%B5%AC%20%EC%A4%91%EC%95%99%EB%8C%80%EB%A1%9C%201121&z=16&hl=ko&output=embed"></iframe></section>
''','유치원, 어린이집, 학원 단체를 위한 호텔 루프탑 물놀이와 체험. 한 타임에 한 팀만 받습니다.','home')

# ───────── 소개
page('about','시설과 단독 이용', ban(vid('h2','하늘에서 본 루프탑 수영장','h2'),'수영장도 연회장도<br>우리 원만 씁니다','예약한 타임에는 다른 손님을 받지 않습니다')+
 sum4(('루프탑','수영장과 식사 자리'),('7층','연회장과 무대'),('한 타임','어린이 40명까지'),('운영','평일 하루 3타임'))+
 '''<section class="s"><p class="big">단체 물놀이에서 선생님을 가장 바쁘게 하는 일은 우리 아이를 찾는 일입니다. 모르는 사람이 섞이지 않으면 그 일이 훨씬 쉬워집니다.</p><p>그래서 한 타임에 한 기관만 받습니다. 스무 명이 와도 마흔 명이 와도 섞지 않습니다. 아이들은 줄 서지 않고 놀고, 선생님은 우리 반만 보면 됩니다.</p></section>'''+
 play('루프탑 수영장',img('poolwide','아무도 없는 루프탑 수영장'),[('물놀이 60분','안전교육을 받고 구명조끼를 입은 뒤 들어갑니다.'),('풀 옆 식사 자리','물에서 나와 멀리 걷지 않습니다. 수영장 바로 옆이 점심 자리입니다.'),('문 여는 때','수영장은 2027년 5월부터 열 예정입니다. 쉬는 계절에는 실내 DAY로 오시면 됩니다.')])+
 play('7층 연회장',vid('wedding','연회장 꽃길을 걷는 아이들'),[('무대와 객석','결혼식을 하던 자리에서 미니웨딩, 패션쇼, 마술, 졸업식, 생일잔치를 합니다.'),('그 자리에서 식사','행사가 끝나면 자리를 옮기지 않고 바로 식탁에 앉습니다.'),('비와 더위 걱정 없음','실내라서 날씨가 바뀌어도 순서가 그대로 갑니다.')],'l')+
 '''<section class="s up"><h2>도착해서 돌아갈 때까지</h2><div class="tri" style="margin-top:28px"><div><h3>도착</h3><p>아이마다 이름표를 나눠 주고, 물에 들어가기 전에 다 같이 안전교육을 받습니다.</p></div><div><h3>이동</h3><p>루프탑과 7층을 오갈 때 반별로 나눠 움직입니다. 인원은 층을 옮길 때마다 선생님과 함께 셉니다.</p></div><div><h3>귀원</h3><p>샤워와 환복 시간을 일정 안에 넣었습니다. 단체사진을 찍고 마른 옷으로 버스에 탑니다.</p></div></div></section>'''+
 f'<section class="s up"><div class="shots" style="margin:0"><figure>{img("poolside","풀 옆 식탁에 둘러앉은 아이들")}</figure><figure>{img("h3a","선생님과 손잡고 걷는 아이들")}</figure></div></section>'+
 side('3층 놀이터도 준비합니다',['약 418평 한 층에 모래놀이터, 중장비, 에어바운스, 블록, 디지털 놀이터, 운전면허장을 넣을 계획입니다.'],img('drive','전동차를 타고 신호를 기다리는 아이'),'','<p><a class="btn w" href="floor3.html">3층 구역 보기</a></p>')+go('원하는 날짜가 비어 있는지 보세요'))

# ───────── 3층
Z=[('대형 모래놀이터','모래 언덕을 오르고, 화석을 파내고, 숨긴 보물을 찾습니다.',6,18,14,37),('어린이 중장비','안전모와 작업복을 입고 미니 굴착기로 모래를 나릅니다.',6,56,14,37),('에어바운스 장애물','큰 미끄럼틀과 터널을 지나 팀으로 겨룹니다.',85.5,18,12,37),('대형 블록 건축','아이가 들어갈 수 있는 크기의 집과 성을 짓습니다.',85.5,56,12,37),('디지털 놀이터','바닥과 벽에서 움직이는 그림을 밟고 던지며 놉니다.',33,18.5,30.5,19.5),('어린이 운전면허','저속 전동차로 신호를 지키며 돌고 면허증을 받습니다.',36,70,19,22)]
page('floor3','3층 놀이터', ban(img('sand','모래놀이터에서 노는 아이들',lazy=False),'3층 놀이터','한 층에 여섯 가지 놀이를 준비하고 있습니다')+
 sum4(('위치','호텔 3층'),('넓이','약 418평, 공용부 포함'),('구역','여섯 가지'),('상태','준비 중'))+
 '<section class="s"><p class="big">집에서는 못 하는 놀이만 골랐습니다. 마음껏 파고, 들어갈 만큼 크게 짓고, 신호를 지키며 운전합니다.</p><ul class="zl">'+''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b,*_ in Z)+'</ul></section>'
 +f'<section class="s up"><h2>파고, 찾고, 나르고</h2><div class="shots"><figure>{img("sand1","모래를 파는 아이들")}</figure><figure>{img("sand","모래 언덕에서 노는 아이들")}</figure></div></section>'
 +side('면허증을 받는 아이들',['출발 전에 빨간불과 초록불, 횡단보도 앞에서 멈추는 법을 배웁니다.','한 바퀴를 돌며 약속을 지키면 이름을 넣은 어린이 면허증을 줍니다.'],img('drive1','전동차를 모는 아이'),'l')
 +'<section class="s up"><h2>구역 배치 계획</h2><div class="plan"><img src="img/plan.jpg" alt="3층 평면도" loading="lazy">'+''.join(f'<span class="z" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%">{dict([('대형 모래놀이터','모래놀이터'),('어린이 중장비','중장비'),('에어바운스 장애물','에어바운스'),('대형 블록 건축','블록')]).get(n,n)}</span>' for n,_,x,y,w,h in Z)+'</div></section>'
 +'<section class="s up"><p class="big">문을 열기 전까지는 루프탑과 7층 프로그램으로 예약을 받습니다.</p></section>'+go('지금 예약할 수 있는 날짜를 보세요'))

# ───────── 프로그램 목록
L=[('swim',vid('hero','물놀이와 풀 옆 점심'),'물놀이 60분을 하고 한식 도시락, 김밥과 우동, 샌드위치 중에서 고른 점심을 먹습니다. 약 2시간 30분입니다.','루프탑, '+PSW),
 ('snack',img('towel','수건을 두르고 간식을 먹는 아이들'),'물놀이 60분을 하고 풀 옆에서 간식을 먹습니다. 2시간이면 끝납니다.','루프탑, '+PSN),
 ('pool',vid('pool','물놀이하는 아이들'),'60분 물놀이를 하고 풀 옆에서 도시락을 먹습니다. 샤워하고 옷을 갈아입은 뒤 7층 프로그램까지 이어집니다.','루프탑과 7층, '+P39),
 ('birthday',vid('bday','생일 케이크 앞의 아이들'),'이달에 태어난 친구들이 주인공입니다. 고깔을 만들고 케이크 앞에서 노래를 부르고 카드를 건넵니다.','7층'),
 ('wedding',vid('wedding','꽃길을 걷는 아이들'),'신랑 신부, 사회자, 꽃을 드는 친구까지 역할을 나눕니다. 예식이 끝나면 하객이 되어 점심을 먹습니다.','7층'),
 ('fashion',vid('fashion','런웨이를 걷는 아이'),'입고 싶은 옷을 고르고 걷는 법을 연습한 다음 음악에 맞춰 무대로 나갑니다.','7층'),
 ('magic',img('magic1','마술을 보는 아이들'),'마술을 보고, 하나를 배워서 친구 앞에서 직접 해 봅니다.','7층, 진행비 견적'),
 ('graduation',img('grad1','졸업 가운을 입은 아이들'),'원에서 하던 졸업식을 호텔 연회장으로 옮깁니다. 입장부터 사진까지 순서를 함께 짭니다.','7층')]
page('programs','프로그램','<section class="top"><h1>프로그램</h1><p>수영과 식사, 수영과 간식은 루프탑에서 놀고 먹고 돌아가는 일정입니다. 물놀이 DAY와 실내 DAY에는 7층 프로그램 하나가 들어 있습니다.</p></section><section class="s" style="padding-top:0"><div class="pl" style="margin:0">'+''.join(f'<a href="{k}.html"><figure>{m}</figure><div><h2>{dict(PG)[k]}</h2><p>{d}</p><p>{w}</p></div><em>자세히 보기</em></a>' for k,m,d,w in L)+'</div></section>'
 '<section class="s up"><h2>우리 반에는 어떤 게 맞을까요</h2><div class="wrap"><table class="tb"><tr><th>이런 날이라면</th><th>프로그램</th><th>아이가 하는 일</th></tr><tr><td>여름 소풍, 물놀이 체험</td><td>수영과 식사</td><td>물에서 놀기, 풀 옆 점심</td></tr><tr><td>점심은 원에서 먹는 날</td><td>수영과 간식</td><td>물에서 놀기, 풀 옆 간식</td></tr><tr><td>하루를 꽉 채우는 날</td><td>물놀이 DAY</td><td>물에서 놀기, 풀 옆 점심, 7층 프로그램</td></tr><tr><td>월별 생일 모음</td><td>어린이집 생일잔치</td><td>고깔 만들기, 축하 노래, 카드 건네기</td></tr><tr><td>가족, 약속을 배우는 주간</td><td>미니웨딩</td><td>역할 맡기, 꽃길 만들기, 약속 말하기</td></tr><tr><td>발표회, 자신감 키우기</td><td>나도 패션왕</td><td>옷 고르기, 걷기 연습, 무대 서기</td></tr><tr><td>어린이날, 연말 행사</td><td>꼬마 마술학교</td><td>마술 보기, 배우기, 해 보기</td></tr><tr><td>졸업, 수료</td><td>호텔 졸업식</td><td>입장, 졸업장 받기, 사진 찍기</td></tr></table></div></section>'+go('정했으면 날짜를 고르세요'))

RAIN7='7층 실내에서 하니 비가 와도 순서가 그대로 갑니다. 물놀이 DAY로 예약했다면 물놀이만 빼고 실내 DAY로 바꿀 수 있습니다.'
WHAT7=['7층 연회장 단독 이용','프로그램 하나 진행','식사(3타임은 간식)','이름표와 단체사진 시간']
def S7(age='만 3세부터'): return sum4(('장소','7층 연회장'),('시간','약 60분에서 90분'),('나이와 인원',age+', 40명까지'),('식사','그 자리에서 바로'))
CHG=('물놀이도 같이 할 수 있나요?',f'네. 물놀이 DAY({P39})를 고르면 루프탑 물놀이와 이 프로그램을 하루에 모두 합니다. 이 프로그램만 하면 실내 DAY({P29})입니다.')
# 물놀이
page('pool','물놀이 DAY', ban(vid('pool','루프탑 수영장에서 물놀이하는 아이들'),'물놀이 DAY','우리 반만 있는 루프탑에서 놀고, 그 옆에서 점심을 먹습니다')+
 sum4(('장소','호텔 루프탑'),('시간','물놀이 60분, 하루 3타임'),('인원','어린이 40명까지'),('식사','풀 옆 도시락, 3타임은 간식'))+
 flow('하루가 이렇게 흘러갑니다','1타임 기준입니다. 2타임은 7층 프로그램을 먼저 하고 물놀이로 마칩니다. 3타임은 오후에 시작해 점심 대신 간식을 먹습니다.',[
 ('10:00','도착, 안전교육','이름표를 달고 자리에 앉아 물에서 지킬 약속을 배웁니다. 뛰지 않기, 선생님이 부르면 멈추기, 혼자 들어가지 않기.',('h3a','선생님과 손잡고 수영장으로 가는 아이들')),
 ('10:20','루프탑 물놀이 60분','구명조끼를 입고 발부터 천천히 들어갑니다. 가운데에 한 번 쉬면서 물을 마시고 화장실에 다녀옵니다.',('pool','물에서 노는 아이들')),
 ('11:20','풀 옆 도시락','수건을 두르고 바로 옆자리에 앉습니다. 갓 올라온 도시락을 친구들과 함께 엽니다.',('boxes','밥과 불고기, 과일이 담긴 어린이 도시락')),
 ('12:00','샤워, 환복','반별로 나눠 씻고 마른 옷으로 갈아입습니다. 젖은 옷은 아이 이름을 적은 봉투에 담습니다.',None),
 ('12:30','7층 프로그램','미니웨딩, 패션쇼, 마술, 졸업식, 생일잔치 가운데 미리 고른 하나를 합니다.',None),
 ('13:40','단체사진, 귀원','다 같이 사진을 찍고 짐을 확인한 뒤 버스로 갑니다.',None)])+
 play('물에서 하는 놀이',vid('h1','물장구치며 웃는 아이들','h1'),[('발부터 첨벙','가장자리에 앉아 물장구부터 칩니다. 물이 낯선 아이도 여기서 시작합니다.'),('비치볼 넘기기','둥글게 서서 공을 넘깁니다. 이름을 부르며 던지면 놀이가 더 커집니다.'),('튜브 기차','앞 친구의 튜브를 잡고 한 줄로 수영장을 돕니다.'),('자유 놀이','마지막에는 하고 싶은 대로 놉니다. 먼저 나오고 싶은 아이는 선생님과 옆에서 쉽니다.')])+
 side('점심은 풀 옆에서',['호텔 뷔페 주방에서 만든 도시락을 루프탑으로 올립니다. 아이들은 옷을 갈아입고 식당까지 줄 서서 갈 필요가 없습니다.'],vid('lunch','풀 옆에서 도시락을 먹는 아이들'),'','<p><a class="btn w" href="meal.html">식사 자세히 보기</a></p>')+
 tri(('준비물',['긴팔 래시가드와 수영모','갈아입을 옷과 속옷','큰 수건 한 장','이름 적은 젖은 옷 봉투','물에서 신는 신발']),('포함된 것',['루프탑 수영장 단독 이용','구명조끼','도시락 또는 간식','7층 프로그램 하나','안전교육과 이름표']),('비가 오면',f'천둥, 번개, 강한 바람이 있는 날에는 물에 들어가지 않습니다. 실내 DAY로 바꾸면 요금은 {P29}이 되고, 다른 날로 옮길 수도 있습니다.'))+
 f'<section class="s up"><div class="shots" style="margin:0"><figure>{img("poolside","풀 옆 식탁에 둘러앉아 도시락을 먹는 아이들")}</figure><figure>{img("towel","수건으로 머리를 말리며 간식을 먹는 아이들")}</figure></div></section>'+
 qa([('물을 무서워하는 아이는 어떻게 하나요?','억지로 들어가지 않습니다. 가장자리에서 발만 담그거나 옆에서 비눗방울과 공으로 놀다가, 마음이 바뀌면 그때 들어갑니다.'),('기저귀를 하는 아이도 되나요?','방수 기저귀를 입으면 됩니다. 예약 메모에 인원을 적어 주시면 순서를 짤 때 챙깁니다.'),('구명조끼 크기는 어떻게 고르나요?','예약할 때 적은 나이를 보고 크기를 나눠 준비합니다. 유난히 작거나 큰 아이가 있으면 메모로 알려 주세요.'),('선생님도 물에 들어가나요?','반 아이들을 가장 잘 아는 분이 물 안에 함께 있는 편이 좋습니다. 선생님도 젖어도 되는 옷과 갈아입을 옷을 챙겨 주세요.'),('수영장은 언제 여나요?','2027년 5월부터 받을 예정입니다. 그 전에는 실내 DAY로 예약할 수 있습니다.')])+
 more(['swim','snack','birthday'])+go('우리 반 물놀이 날을 정하세요','','pool'))
# 수영과 식사만
SW = [(s['n'], s['sw']) for s in D['slot'].values()]
page('swim','수영과 식사', ban(vid('hero','수영장에서 놀고 풀 옆에서 점심을 먹는 아이들'),'수영과 식사','루프탑에서 놀고, 먹고, 돌아갑니다')+
 sum4(('장소','호텔 루프탑 단독 이용'),('시간','약 2시간 30분'),('인원','어린이 40명까지'),('요금',PSW+(', 어린이 한 명' if PK['swim']['p'] else '')))+
 '<section class="s"><p class="big">물놀이 60분을 하고 풀 옆에서 고른 점심을 먹습니다. 옮겨 다니지 않아 어린 반도 편합니다.</p></section>'+
 '<section class="s up"><h2>시간표</h2><div class="days">'+''.join(f'<div><h3>{n}<span>{x["t"]}</span></h3><ol>'+''.join(f'<li><time>{a}</time>{b}</li>' for a,b in x['l'])+'</ol></div>' for n,x in SW)+'</div></section>'+
 play('물놀이 60분',img('pool','루프탑 수영장에서 노는 아이들'),[('안전교육 먼저','이름표를 달고 물에서 지킬 약속을 배웁니다. 구명조끼는 저희가 준비합니다.'),('가운데 한 번 쉬기','물을 마시고 화장실에 다녀온 뒤 다시 들어갑니다.'),('우리 반만','물놀이 시간에 다른 기관이나 손님이 들어오지 않습니다.')])+
 '<section class="s up" style="padding-bottom:clamp(26px,3vw,44px)"><h2>식사는 셋 중에서 고르세요</h2><p class="lead">고른 식사를 물놀이 시간에 맞춰 풀 옆으로 올립니다. 2타임은 먼저 먹고 잠시 쉰 뒤 물에 들어갑니다.</p></section>'+foods()+
 snacks('간식을 더할 수도 있어요','물에서 나오면 금방 배가 고픕니다. 예약할 때 고르면 요금에 더해집니다. 어린이 한 명 금액입니다.')+
 f'<section class="s up"><div class="shots" style="margin:0"><figure>{img("lunch1","풀 옆에서 점심을 먹는 아이들")}</figure><figure>{img("towel","수건을 두르고 간식을 먹는 아이들")}</figure></div></section>'+
 tri(('준비물',['긴팔 래시가드와 수영모','갈아입을 옷과 속옷','큰 수건 한 장','이름 적은 젖은 옷 봉투','물통']),('포함된 것',['루프탑 수영장 단독 이용','구명조끼','고른 식사','안전교육과 이름표']),('비가 오면',f'물놀이를 할 수 없는 날에는 다른 날로 옮기거나 실내 DAY({P29})로 바꿉니다.'))+
 qa([('물놀이 DAY와 무엇이 다른가요?',f'물놀이 DAY({P39})에는 미니웨딩이나 마술학교 같은 7층 프로그램 하나가 더 들어 있습니다. 물놀이 시간은 같습니다.'),('나중에 프로그램을 더할 수 있나요?','됩니다. 내 화면에서 예약을 열어 물놀이 DAY로 바꾸면 금액이 다시 계산됩니다.'),('풍선이나 페이스페인팅도 부를 수 있나요?','됩니다. 예약할 때 추가 이벤트에서 고르면 됩니다.')])+more(['snack','pool','birthday'])+go('물놀이하고 점심 먹는 날을 정하세요','','swim'))
# 수영과 간식
SN = [(s['n'], s['sn']) for s in D['slot'].values()]
page('snack','수영과 간식', ban(vid('h1','물장구치며 웃는 아이들','h1'),'수영과 간식','놀고, 간식 먹고, 두 시간이면 끝납니다')+
 sum4(('장소','호텔 루프탑 단독 이용'),('시간','2시간'),('인원','어린이 40명까지'),('요금',PSN+', 어린이 한 명'))+
 '<section class="s"><h2>시간표</h2><div class="days">'+''.join(f'<div><h3>{n}<span>{x["t"]}</span></h3><ol>'+''.join(f'<li><time>{a}</time>{b}</li>' for a,b in x['l'])+'</ol></div>' for n,x in SN)+'</div></section>'+
 '<section class="s up"><h2>간식 하나를 고르세요</h2><p class="lead">요금에 들어 있습니다. 예약할 때 한 가지를 고르면 풀 옆으로 올립니다.</p><ul class="snk s5">'+''.join(f'<li>{img(x["i"],x["n"])}<b>{x["n"]}</b></li>' for x in D['snack'] if x['p'])+'</ul></section>'+
 side('물놀이는 똑같이 60분',['시간이 짧아도 물놀이는 줄이지 않습니다. 안전교육을 받고 구명조끼를 입은 뒤 우리 반만 들어갑니다.'],img('poolwide','아무도 없는 루프탑 수영장'))+
 tri(('준비물',['긴팔 래시가드와 수영모','갈아입을 옷과 속옷','큰 수건 한 장','이름 적은 젖은 옷 봉투','물통']),('포함된 것',['루프탑 수영장 단독 이용','구명조끼','고른 간식 하나','안전교육과 이름표']),('비가 오면',f'물놀이를 할 수 없는 날에는 다른 날로 옮기거나 실내 DAY({P29})로 바꿉니다.'))+
 qa([('점심도 먹고 싶으면요?',f'수영과 식사({PSW})를 고르면 됩니다. 한식 도시락, 김밥과 우동, 샌드위치 가운데 하나를 먹습니다.'),('예약한 뒤에 바꿀 수 있나요?','내 화면에서 예약을 열어 패키지를 바꾸면 금액이 다시 계산됩니다.'),('알레르기가 있는 아이는요?','예약 메모에 못 먹는 음식과 인원을 적어 주시면 함께 확인합니다.')])+more(['swim','pool','birthday'])+go('두 시간 나들이 날짜를 정하세요','','snack'))
# 생일
page('birthday','어린이집 생일잔치', ban(vid('bday','고깔을 쓰고 케이크 앞에서 노래하는 아이들'),'어린이집 생일잔치','이달에 태어난 친구들이 오늘의 주인공입니다')+S7()+
 flow('노래부터 케이크까지','생일인 아이는 한 명이어도 여러 명이어도 됩니다. 축하하는 아이들도 구경만 하지 않도록 저마다 할 일을 줍니다.',[
 ('처음 10분','고깔 만들기','스티커와 색종이로 저마다 고깔을 꾸밉니다. 생일인 아이는 왕관을 받습니다.',('bday-p','고깔을 쓴 아이들')),
 ('10분','주인공 입장','친구들이 두 줄로 서서 손으로 문을 만들고, 이름을 부르면 주인공이 그 사이로 들어옵니다.',None),
 ('20분','노래와 촛불','케이크 앞에 모여 노래를 부릅니다. 촛불은 한 명씩 차례로 끌 수 있게 다시 켭니다.',None),
 ('30분','축하 카드 건네기','원에서 미리 만든 카드나 그 자리에서 그린 그림을 친구가 직접 건넵니다.',('cake','케이크를 나눠 먹으며 카드를 건네는 아이들')),
 ('40분','몸으로 노는 시간','풍선 띄우기, 음악이 멈추면 얼음 하기처럼 다 함께 하는 놀이를 합니다.',None),
 ('마지막','케이크 나눠 먹기, 사진','자리에 앉아 케이크와 식사를 하고 생일 친구들끼리, 반끼리 사진을 찍습니다.',None)])+
 play('원에서 정해 주세요',vid('bday','생일 케이크와 아이들'),[('주인공 이름과 수','이달 생일만 모을지, 석 달을 묶을지 정하면 무대 자리를 맞춥니다.'),('좋아하는 색이나 주제','공룡, 우주, 꽃처럼 하나만 알려 주시면 풍선과 상차림 색을 맞춥니다.'),('축하 방식','노래, 춤, 편지 읽기 가운데 아이들이 연습한 것이 있으면 순서에 넣습니다.')])+
 tri(('준비물',['생일인 아이 이름과 사진','친구에게 줄 카드(원에서 만들었다면)','입고 싶은 옷']),('포함된 것',WHAT7+['생일상 구성과 비용은 상담 뒤 안내']),('비가 오면',RAIN7))+
 ban(img('m-cake','초를 켠 딸기 생일 케이크와 조각케이크'),'촛불 끄고<br>다 같이 케이크','한 조각씩 나눠 먹습니다','h2')+'<div style="height:clamp(52px,6.4vw,104px)"></div>'+
 qa([('케이크는 어떻게 준비하나요?','인원과 알레르기를 확인하고 크기와 종류를 함께 정합니다. 생일상 비용은 구성에 따라 달라 상담 뒤에 알려 드립니다.'),('달걀이나 우유를 못 먹는 아이가 있어요.','예약 메모에 적어 주세요. 케이크 대신 먹을 것을 함께 정합니다.'),('부모님도 올 수 있나요?','원하시면 메모에 예상 인원을 적어 주세요. 자리와 식사가 달라지므로 먼저 맞춰 봅니다.'),CHG])+more(['pool','magic','fashion'])+go('생일 친구들의 날을 정하세요','어린이집 생일잔치'))
# 웨딩
page('wedding','미니웨딩', ban(vid('wedding','꽃길을 걷는 꼬마 신랑과 신부'),'미니웨딩','꼬마 신랑과 신부가 친구들이 만든 꽃길을 걷습니다')+S7()+
 flow('입장부터 식사까지','결혼 놀이는 약속과 축하를 배우는 역할 놀이입니다. 신랑과 신부만이 아니라 반 아이 모두가 할 일을 맡습니다.',[
 ('처음 20분','역할과 옷 고르기','신랑과 신부, 사회자, 반지를 나르는 친구, 꽃잎을 뿌리는 친구, 축가 팀 가운데 하고 싶은 것을 고릅니다.',('dress','드레스와 턱시도 앞에서 옷을 고르는 아이들')),
 ('20분','꽃길 만들기','하객을 맡은 아이들이 꽃과 리본을 놓아 길을 꾸밉니다.',None),
 ('30분','입장','음악이 나오면 꽃잎 팀이 앞장서고 주인공들이 들어옵니다. 여러 쌍이 차례로 해도 됩니다.',None),
 ('40분','약속 말하기','장난감을 나눠 쓰겠습니다, 친구가 울면 옆에 있겠습니다. 아이들이 지을 약속은 원에서 미리 정해도 좋습니다.',None),
 ('50분','축가와 사진','반이 함께 부르는 노래로 축하하고 꽃길에서 사진을 찍습니다.',None),
 ('이어서','그 자리에서 식사','식이 끝나면 옮기지 않고 둥근 식탁에 앉아 점심을 먹습니다.',('hallmeal','연회장 식탁에서 식사하는 아이들'))])+
 play('모두에게 역할이 있습니다',vid('wedding','꽃길 위의 아이들'),[('신랑과 신부','한 쌍만 뽑지 않아도 됩니다. 원하는 아이가 여럿이면 차례를 나눕니다.'),('사회자와 축가 팀','말하기를 좋아하는 아이, 노래를 좋아하는 아이가 앞에 섭니다.'),('꽃잎과 반지 담당','앞에 나서기 쑥스러운 아이도 맡은 일이 있으면 자연스럽게 걸어 나옵니다.')],'l')+
 tri(('준비물',['흰 양말이나 구두','머리끈, 머리핀','아이들이 말할 약속 한 줄씩']),('포함된 것',WHAT7+['드레스와 턱시도 입어 보기']),('비가 오면',RAIN7))+
 qa([('옷은 아이마다 입을 수 있나요?','예약할 때 적은 인원과 나이를 보고 크기를 준비합니다. 꼭 입히고 싶은 옷이 있으면 가져오셔도 됩니다.'),('드레스를 입기 싫어하는 아이는요?','옷은 아이가 고릅니다. 평소 옷 그대로 꽃잎을 뿌리거나 사회를 봐도 됩니다.'),('짝은 어떻게 정하나요?','짝 없이 혼자 걷거나 친한 친구 셋이 함께 걸어도 됩니다. 원에서 정한 방식대로 진행합니다.'),CHG])+more(['fashion','graduation','pool'])+go('우리 반 예식 날을 정하세요','미니웨딩'))
# 패션
page('fashion','나도 패션왕', ban(vid('fashion','런웨이를 걷는 아이'),'나도 패션왕','무엇을 입을지, 어떻게 걸을지 아이가 정합니다')+S7()+
 flow('고르고, 연습하고, 걷습니다','잘 걷는 아이를 뽑는 자리가 아닙니다. 내가 고른 옷을 입고 친구들 앞을 한 번 걸어 보는 시간입니다.',[
 ('처음 20분','옷과 소품 고르기','옷걸이 앞에서 마음에 드는 옷을 직접 고릅니다. 모자, 안경, 가방도 골라 봅니다.',('dress','옷걸이 앞에서 옷을 고르는 아이들')),
 ('20분','걷기 연습','천천히 걷기, 끝에서 멈추기, 손 흔들기를 연습합니다. 나만의 자세도 하나 정합니다.',None),
 ('30분','패션쇼','이름과 오늘 고른 옷의 이유를 소개하면 음악과 함께 무대로 나갑니다.',('fashion','런웨이 위의 아이')),
 ('50분','모두 함께 한 번 더','마지막에는 반 전체가 나와 함께 걷고 사진을 찍습니다.',None),
 ('이어서','그 자리에서 식사','옷을 갈아입고 바로 식탁에 앉습니다.',None)])+
 play('무대에서 배우는 것',img('fashion','무대에 선 아이'),[('내가 고르는 힘','선생님이 정해 준 옷이 아니라 스스로 고른 옷이라 할 말이 생깁니다.'),('기다리고 박수 치기','내 차례가 아닐 때는 관객이 됩니다. 친구가 나오면 이름을 불러 줍니다.'),('떨려도 해 보기','혼자가 어려우면 둘이 손잡고 걷습니다. 끝까지 갔다 오면 됩니다.')])+
 tri(('준비물',['갈아입기 쉬운 옷','집에서 가져오고 싶은 소품 하나','걷기 편한 신발']),('포함된 것',WHAT7+['의상 입어 보기','음악과 무대 진행']),('비가 오면',RAIN7))+
 qa([('주제를 정할 수 있나요?','직업, 동화 속 주인공, 우리 동네처럼 원에서 배우는 주제가 있으면 메모에 적어 주세요. 의상과 음악을 맞춰 봅니다.'),('영상으로 찍어도 되나요?','원에서 자유롭게 찍으셔도 됩니다. 그 시간에는 우리 원만 있어서 다른 사람이 찍힐 걱정이 적습니다.'),('나이가 다른 반이 함께 와도 되나요?','됩니다. 어린 반이 먼저 걷고 형님 반이 뒤에 나오는 식으로 순서를 나눕니다.'),CHG])+more(['wedding','birthday','pool'])+go('패션쇼 날을 정하세요','나도 패션왕'))
# 마술
page('magic','꼬마 마술학교', ban(img('magic','마술 지팡이를 든 아이들',lazy=False),'꼬마 마술학교','보고 놀라고, 배워서 놀라게 합니다')+S7('만 4세부터 알맞음')+
 flow('관객에서 마술사로','앞부분은 전문 마술사가 보여 주고, 뒷부분은 아이들이 직접 합니다.',[
 ('처음 25분','마술 공연','비둘기 대신 스카프와 공, 카드로 가까이에서 보여 줍니다. 아이들이 무대로 나와 돕습니다.',('magic1','마술을 보는 아이들')),
 ('25분','비밀 하나 배우기','손에 쥔 물건을 사라지게 하는 것처럼 쉬운 마술 하나를 천천히 따라 합니다.',('cards','카드 마술을 배우는 아이들')),
 ('40분','짝에게 보여 주기','둘씩 마주 앉아 서로 해 봅니다. 잘 안 되면 마술사가 옆에서 도와줍니다.',None),
 ('50분','꼬마 마술사 무대','하고 싶은 아이가 앞에 나와 보여 줍니다. 집에 가서 해 볼 말도 하나 연습합니다.',None),
 ('이어서','그 자리에서 식사','배운 마술을 서로 다시 해 보며 밥을 먹습니다.',None)])+
 play('아이들이 해 보는 것',img('magic1','마술에 놀란 아이들'),[('사라지는 공','손을 쥐었다 펴는 순서를 배웁니다. 작은 손으로도 할 수 있습니다.'),('색이 바뀌는 스카프','천천히 당기는 것이 비밀입니다. 기다리는 연습이 됩니다.'),('친구 카드 맞히기','형님 반에게 맞는 마술입니다. 숫자와 그림을 기억해야 합니다.')],'l')+
 tri(('준비물',['주머니 없는 편한 옷','배우고 싶은 마음']),('포함된 것',WHAT7+['마술 진행비는 견적으로 안내']),('비가 오면',RAIN7))+
 qa([('마술 진행비는 얼마인가요?','인원과 시간, 공연만 할지 배우기까지 할지에 따라 다릅니다. 예약을 신청하면 확정하기 전에 견적부터 드립니다.'),('무서워하는 아이도 있을 것 같아요.','큰 소리나 불을 쓰는 마술은 넣지 않습니다. 앞자리가 부담스러우면 뒤에서 봐도 됩니다.'),('다른 프로그램에 마술 공연만 넣을 수 있나요?','됩니다. 예약할 때 추가 이벤트에서 마술 공연을 고르면 견적을 드립니다.'),CHG])+more(['birthday','pool','graduation'])+go('마술학교 여는 날을 정하세요','꼬마 마술학교'))
# 졸업
page('graduation','호텔 졸업식', ban(img('grad','학사모를 쓴 아이들',lazy=False),'호텔 졸업식','원에서 보낸 시간을 호텔 무대에서 마무리합니다')+sum4(('장소','7층 연회장'),('시간','약 60분에서 90분'),('인원','어린이 40명까지'),('식사','그 자리에서 바로'))+
 flow('한 명씩, 이름을 부릅니다','교실 의자를 치우고 현수막을 거는 일부터 덜어 드립니다. 선생님은 아이들 옆에 계시면 됩니다.',[
 ('처음 15분','가운과 학사모','크기에 맞는 가운을 입고 학사모를 씁니다. 반별로 줄을 서 봅니다.',('grad1','가운과 학사모를 쓴 아이들')),
 ('15분','졸업생 입장','음악에 맞춰 두 줄로 들어와 자리에 앉습니다.',None),
 ('20분','졸업장 받기','이름과 함께 되고 싶은 것, 좋아하는 것을 한 줄로 소개하고 단상에 오릅니다.',('diploma','단상에서 졸업장을 받는 아이')),
 ('40분','아이들 무대','노래나 율동, 선생님께 드리는 편지를 넣습니다. 원에서 연습한 것을 그대로 가져오시면 됩니다.',None),
 ('50분','학사모 던지기, 사진','다 함께 학사모를 던지고 반별로, 친구끼리 사진을 찍습니다.',None),
 ('이어서','졸업 식사','같은 자리에서 마지막 점심을 함께 먹습니다.',None)])+
 play('원장님과 미리 맞추는 것',img('grad','졸업장을 든 아이들'),[('식순','축사, 영상, 아이들 무대의 순서와 길이를 원에서 정한 대로 짭니다.'),('이름 부르는 순서','졸업생 명단은 원에서 가지고 계시다가 당일에 불러 주시면 됩니다.'),('가족 자리','가족이 함께 오면 몇 가족인지 메모에 적어 주세요. 자리와 식사를 먼저 맞춰 봅니다.')])+
 tri(('준비물',['졸업장과 상장','아이들 무대 음악','틀고 싶은 사진이나 영상']),('포함된 것',WHAT7+['가운과 학사모 입어 보기']),('비가 오면',RAIN7))+
 qa([('주말에도 할 수 있나요?','지금은 월요일부터 금요일까지 받습니다.'),('수료식도 되나요?','됩니다. 수료하는 반과 졸업하는 반이 함께하면 순서를 둘로 나눕니다.'),('졸업하는 달에는 자리가 빨리 차나요?','한 타임에 한 기관만 받으므로 같은 날에 세 기관까지만 할 수 있습니다. 날짜가 정해졌으면 먼저 신청해 두시고, 확정 전까지 내 화면에서 바꾸시면 됩니다.'),CHG])+more(['wedding','fashion','pool'])+go('졸업식 날짜를 정하세요','호텔 졸업식'))

# ───────── 식사
page('meal','식사', ban(vid('lunch','풀 옆에 앉아 도시락을 먹는 아이들'),'놀고 나면<br>더 맛있는 점심','물에서 나와 바로 옆자리에서 먹습니다')+
 sum4(('1타임','풀 옆 도시락'),('2타임','7층에서 바로 식사'),('3타임','간식'),('요금','모든 패키지에 포함'))+
 '<section class="s"><p class="big">물놀이 뒤에 가장 힘든 일은 젖은 아이들을 데리고 식당까지 가는 것입니다. 그래서 점심이 아이들 쪽으로 옵니다.</p></section>'+
 foods()+'<section class="s" style="padding-bottom:0"><p class="lead" style="margin:0">수영과 식사를 예약하면 셋 중 하나를 고릅니다. 물놀이 DAY 1타임에는 도시락이 들어 있습니다.</p><p style="margin-top:22px"><a class="btn w" href="swim.html">수영과 식사 보기</a></p></section>'+
 snacks('간식도 골라 보세요','수영과 식사를 예약할 때 더할 수 있습니다. 어린이 한 명 금액입니다.')+
 ban(img('m-cake','초를 켠 딸기 생일 케이크'),'생일에는 케이크까지','이달에 태어난 친구들을 케이크 앞에서 축하합니다','h2','','<a class="btn" href="birthday.html">생일잔치 보기</a>')+'<div style="height:clamp(52px,6.4vw,104px)"></div>'+
 side('루프탑 도시락',['호텔 뷔페 주방에서 만든 음식을 아이 몫으로 하나씩 담아 올립니다. 물놀이가 끝나는 시간에 맞춰 풀 옆에 놓습니다.','저마다 자기 상자가 있어서 줄을 서거나 덜어 줄 필요가 없습니다. 선생님도 함께 앉아 드실 수 있습니다.'],img('boxes','밥, 불고기, 달걀말이와 과일이 담긴 도시락'))+
 f'<section class="s up"><div class="shots" style="margin:0"><figure>{img("lunch1","풀 옆에서 도시락을 여는 아이들")}</figure><figure>{img("h3b","수건을 두르고 주먹밥을 먹는 아이")}</figure></div></section>'+
 side('연회장 식사',['미니웨딩과 졸업식, 생일잔치는 끝난 자리에서 바로 먹습니다. 하객이 된 기분으로 둥근 식탁에 둘러앉습니다.','상차림은 인원과 나이에 맞춰 예약을 확정할 때 함께 정합니다.'],img('hallmeal','연회장 둥근 식탁에서 식사하는 아이들'),'l')+
 side('오후에는 간식',['14:30에 시작하는 3타임은 점심을 먹고 오는 시간이라 간식을 냅니다. 물에서 나와 몸을 닦고 먹은 뒤 샤워하러 갑니다.'],img('towel','수건을 두르고 과일을 먹는 아이들'))+
 '<section class="s up"><h2>알레르기는 이렇게 챙깁니다</h2><div class="tri" style="margin-top:28px"><div><h3>예약할 때</h3><p>못 먹는 음식과 인원을 메모에 적습니다. 아이 이름은 적지 않으셔도 됩니다.</p></div><div><h3>확정할 때</h3><p>메뉴를 알려 드리고 바꿔야 할 음식을 함께 확인합니다.</p></div><div><h3>먹기 전에</h3><p>따로 만든 몫은 선생님께 먼저 보여 드리고 아이에게 건넵니다.</p></div></div></section>'+
 qa([('메뉴는 언제 알 수 있나요?','예약을 확정할 때 그날 메뉴를 알려 드립니다. 원에서 식단을 가정에 안내할 시간이 있도록 미리 드립니다.'),('원에서 도시락을 싸 가도 되나요?','식사가 요금에 들어 있습니다. 알레르기 때문에 꼭 필요한 아이는 따로 싸 오셔도 됩니다.'),('선생님 식사는요?','인원을 메모에 적어 주시면 금액을 함께 알려 드립니다.'),('물과 음료는요?','아이마다 물통을 하나씩 가져오면 물놀이 사이에도 마시기 좋습니다.')])+go('점심까지 들어 있는 하루'))

# ───────── 이용 안내
SL=''.join(f'<div><h3>{s["n"]}<span>{s["t"]}</span></h3><ol>'+''.join(f'<li><time>{a}</time>{b}</li>' for a,b in s['l'])+'</ol></div>' for s in D['slot'].values())
EV=''.join(f'<tr><th>{e["n"]}</th><td>{e["d"]}</td><td><b>{won(e["p"]) if e["p"] else "견적"}</b></td></tr>' for e in D['ev'])
page('guide','이용 안내',f'''<section class="top"><h1>이용 안내</h1><p>시간표와 요금, 챙길 것을 한 화면에 모았습니다. 원에서 안내문을 만들 때 그대로 옮겨 쓰셔도 됩니다.</p></section>
<section class="s" id="time" style="padding-top:10px"><h2>시간표</h2><p class="lead">물놀이 DAY 기준입니다. 실내 DAY는 물놀이와 샤워 시간을 빼고 7층 프로그램과 식사로 진행합니다. <a href="swim.html">수영과 식사</a>, <a href="snack.html">수영과 간식</a>은 시간표가 따로 있습니다.</p><div class="days">{SL}</div></section>
<section class="s up" id="fee"><h2>요금</h2><div class="wrap"><table class="tb"><tr><th>패키지</th><th>들어 있는 것</th><th>어린이 한 명</th></tr>'''+''.join(f'<tr><th>{p["n"]}</th><td>{p["d"]}</td><td><b>{price(p)}</b></td></tr>' for p in D['pack'])+f'''</table></div><p class="cap">수영과 식사에는 간식을 더할 수 있습니다. 한 명에 '''+', '.join(f'{x["n"]} {won(x["p"])}' for x in D['snack'] if x['p'])+f'''입니다.</p><p class="cap">어린이 24명이 수영과 식사로 오면 {won(24*PK["swim"]["p"])}입니다. 마술 진행비와 생일상은 견적으로 따로 알려 드립니다.</p>
<h2 style="margin-top:64px">추가 이벤트</h2><p class="lead">어떤 프로그램에도 더할 수 있습니다. 한 번 부르는 하루 금액입니다.</p><div class="wrap"><table class="tb">{EV}</table></div></section>
<section class="s up"><h2>예약은 이렇게 됩니다</h2><div class="play" style="grid-template-columns:1fr 1fr"><figure>{img("lunch","연회장 식탁에 앉은 아이들과 선생님")}</figure><ul><li><h3>1. 날짜와 타임 고르기</h3><p>달력에서 비어 있는 타임을 고르고 인원과 프로그램을 적습니다.</p></li><li><h3>2. 운영팀 확인</h3><p>신청하면 그 타임은 바로 잡힙니다. 내용을 보고 담당 선생님께 전화로 확인합니다.</p></li><li><h3>3. 확정</h3><p>메뉴와 준비물, 버스 시간을 맞추고 확정합니다. 상태는 내 화면에서 볼 수 있습니다.</p></li><li><h3>4. 바꾸기와 취소</h3><p>인원과 날짜는 내 화면에서 바꿉니다. 바꾸면 다시 확인을 거칩니다.</p></li></ul></div></section>
<section class="s up" id="bring"><h2>준비물</h2><div class="tri" style="margin-top:28px"><div><h3>물놀이 DAY</h3><ul><li>긴팔 래시가드와 수영모</li><li>갈아입을 옷과 속옷</li><li>큰 수건 한 장</li><li>젖은 옷 봉투</li><li>물통</li></ul></div><div><h3>실내 DAY</h3><ul><li>갈아입기 쉬운 옷</li><li>걷기 편한 신발</li><li>고른 프로그램에 맞는 소품</li><li>물통</li></ul></div><div><h3>선생님</h3><ul><li>반별 명단</li><li>평소 먹는 약과 비상 연락처</li><li>젖어도 되는 옷</li><li>알레르기 아이 확인</li></ul></div></div><p class="cap">모든 물건에 이름을 적어 주세요. 구명조끼는 저희가 준비합니다.</p></section>
<section class="s up side" id="rain"><div><h2>비 오는 날</h2><p>천둥, 번개, 강한 바람이 있으면 물놀이를 하지 않습니다. 전날 날씨를 보고 전화로 먼저 의논합니다.</p><p>그대로 오시면 7층 프로그램과 식사로 하루를 채우고 요금은 실내 DAY({P29})로 바뀝니다. 다른 날로 옮길 때는 내 화면에서 비어 있는 날짜를 고르면 됩니다.</p></div><figure>{img("magic1","마술 지팡이를 든 아이")}</figure></section>
'''+qa(HOMEQA+[('예약은 며칠 전까지 해야 하나요?','이용일 7일 전까지 받습니다. 식사와 구명조끼, 의상을 인원에 맞춰 준비하는 시간입니다.'),('인원이 바뀌면 어떻게 하나요?','내 화면에서 예약을 열어 숫자만 고치면 금액이 다시 계산됩니다.'),('한 타임에 40명이 넘으면요?','두 타임으로 나눠 신청해 주세요. 1타임과 3타임을 쓰면 오전 반과 오후 반으로 나눌 수 있습니다.'),('돈은 언제 내나요?','신청할 때는 내지 않습니다. 확정하면서 금액과 내는 방법을 알려 드립니다.'),('사전 답사를 할 수 있나요?','전화 1551-1649로 원하는 날을 알려 주세요. 행사가 없는 시간에 맞춥니다.'),('사진을 원 홈페이지에 올려도 되나요?','원에서 찍은 사진은 가정의 동의를 받은 범위에서 자유롭게 쓰시면 됩니다.')],id='qa')+go('비어 있는 날짜를 보세요'))

# ───────── 오시는 길
page('way','오시는 길','''<section class="top"><h1>오시는 길</h1><p>부산 연제구 중앙대로 1121. 연산동 큰길에 있습니다.</p></section><section class="s" style="padding-top:0"><iframe class="map" style="margin:0" title="지도" loading="lazy" src="https://maps.google.com/maps?q=%EB%B6%80%EC%82%B0%20%EC%97%B0%EC%A0%9C%EA%B5%AC%20%EC%A4%91%EC%95%99%EB%8C%80%EB%A1%9C%201121&z=17&hl=ko&output=embed"></iframe><p style="display:flex;gap:10px;flex-wrap:wrap;margin-top:18px"><a class="btn m" target="_blank" rel="noopener" href="https://map.naver.com/p/search/%EB%B6%80%EC%82%B0%20%EC%97%B0%EC%A0%9C%EA%B5%AC%20%EC%A4%91%EC%95%99%EB%8C%80%EB%A1%9C%201121">네이버 지도로 열기</a><a class="btn m w" target="_blank" rel="noopener" href="https://map.kakao.com/?q=%EB%B6%80%EC%82%B0%20%EC%97%B0%EC%A0%9C%EA%B5%AC%20%EC%A4%91%EC%95%99%EB%8C%80%EB%A1%9C%201121">카카오맵으로 열기</a><button class="btn m w" type="button" data-copy="부산 연제구 중앙대로 1121">주소 복사</button></p></section>'''+
 tri(('버스로 오실 때','내비게이션에 중앙대로 1121을 넣으면 됩니다. 아이들이 내리는 자리와 버스가 기다릴 곳은 차 크기와 대수에 따라 달라, 예약을 확정할 때 지도와 함께 보내 드립니다.'),('지하철로 오실 때','부산 지하철 1호선과 3호선이 만나는 연산역에서 내려 걸어옵니다. 물놀이 짐이 있는 날은 버스가 편합니다.'),('도착하면','시작 시간 10분 전에 도착하면 이름표를 나눠 주고 바로 시작할 수 있습니다. 늦어지면 1551-1649로 알려 주세요.'))+
 f'<section class="s up"><div class="ban" style="min-height:0;height:clamp(230px,32vw,540px)">{img("h3a","선생님과 손잡고 걷는 아이들")}</div></section>'+
 qa([('버스가 두 대인데 괜찮은가요?','예약 메모에 버스 크기와 대수를 적어 주세요. 내리는 순서를 나눠 드립니다.'),('시간보다 일찍 도착하면요?','앞 타임 아이들과 섞이지 않게 준비하고 있어서 시작 10분 전부터 들어올 수 있습니다.'),('돌아가는 버스는 몇 시에 부르면 되나요?','1타임은 14:00, 2타임은 14:40, 3타임은 17:30에 맞추면 됩니다.')])+go('날짜를 정했다면'))

# ───────── 회원 혜택
page('benefits','회원 혜택',f'''<section class="top"><h1>회원 혜택</h1><p>유치원, 어린이집, 학원이면 무료로 가입합니다. 한 번 가입하면 예약과 포인트, 쿠폰을 내 화면에서 모두 봅니다.</p></section>
<section class="s" style="padding-top:10px"><div class="won" style="margin:0"><div><b><span data-set="rate">3</span>% 적립</b>이용을 마친 금액에서</div><div><b><span data-set="hotel">10</span>% 할인</b>호텔 객실 예약 쿠폰</div></div></section>'''+
 play('포인트',img('lunch1','도시락을 먹는 아이들'),[('쌓이는 때','이용을 마치면 낸 금액의 <span data-set="rate">3</span>%가 저절로 들어옵니다.'),('쓰는 법','예약할 때 쓸 만큼 적으면 1포인트가 1원으로 빠집니다. 최소 금액은 없습니다.'),('취소하면','예약에 쓴 포인트는 바로 돌아옵니다.')])+
 play('호텔 예약 할인 쿠폰',img('poolwide','호텔 루프탑'),[('받는 때','가입하면 한 장, 이용을 마칠 때마다 한 장을 드립니다.'),('누가 쓰나요','원장님과 선생님의 숙박, 멀리서 오는 가족의 숙박에 쓸 수 있습니다.'),('쓰는 법','내 화면에서 쿠폰을 열고 묵을 날짜와 객실 수를 적으면 운영팀이 예약을 도와드립니다.')],'l')+
 f'<section class="s up"><h2>포인트는 이만큼 쌓입니다</h2><div class="wrap"><table class="tb"><tr><th>인원</th><th>수영과 식사</th><th>쌓이는 포인트</th></tr>'+''.join(f'<tr><th>{n}명</th><td>{won(n*32000)}</td><td><b data-earn="{n*32000}">{n*32000*3//100:,}</b></td></tr>' for n in (15,24,40))+'</table></div></section>'+
 qa([('기관마다 하나씩 가입하나요?','네. 예약과 포인트가 기관에 쌓이므로 담당 선생님이 바뀌어도 이어서 쓸 수 있습니다. 담당자 이름은 내 화면에서 바꿉니다.'),('포인트를 돈으로 받을 수 있나요?','예약할 때만 쓸 수 있습니다.'),('탈퇴하면 어떻게 되나요?','남은 포인트와 쿠폰은 사라집니다. 내 화면에서 바로 탈퇴할 수 있습니다.')])+'<section class="go"><h2>가입하고 첫 쿠폰을 받으세요</h2><a class="btn" href="join.html">회원가입</a></section>')

# ───────── 회원, 예약
page('booking','예약','<section class="top"><h1 id="bt">예약</h1><p>날짜와 타임을 고르면 그 시간은 우리 원만 씁니다.</p></section><section class="s" style="padding-top:0" id="app"></section>')
TY=''.join(f'<option>{x}</option>' for x in ('유치원','어린이집','학원','기타 단체'))
PER=f'<label>기관 구분<select name="type">{TY}</select></label><label>기관명<input name="org" required maxlength="60" autocomplete="organization"></label><label>담당자<input name="name" required maxlength="40" autocomplete="name"></label><label>연락처<input name="tel" type="tel" required maxlength="20" autocomplete="tel" placeholder="010-0000-0000"></label><label class="w2">지역<input name="area" maxlength="40" placeholder="예: 부산 연제구"></label>'
page('join','회원가입',f'<section class="s"><div class="box"><h1>회원가입</h1><p class="lead">가입하면 호텔 객실 <span data-set="hotel">10</span>% 할인 쿠폰을 바로 드립니다.</p><form id="join" class="f" novalidate>{PER}<label class="w2">이메일<input name="email" type="email" required maxlength="120" autocomplete="email" placeholder="로그인할 때 씁니다"></label><label>비밀번호<input name="pw" type="password" required minlength="8" autocomplete="new-password" placeholder="8자 이상"></label><label>비밀번호 한 번 더<input name="pw2" type="password" required autocomplete="new-password"></label><label class="ck w2"><input type="checkbox" name="agree" value="1"><span><a href="terms.html" target="_blank">이용약관</a>과 <a href="privacy.html" target="_blank">개인정보 수집</a>에 동의합니다</span></label><div class="w2"><button class="btn wide">가입하기</button><p class="cap">이미 가입했다면 <a href="login.html">로그인</a></p></div></form></div></section>')
page('login','로그인','<section class="s"><div class="box" style="max-width:480px"><h1>로그인</h1><form id="login" class="f" style="grid-template-columns:1fr" novalidate><label>이메일<input name="email" type="email" required autocomplete="email"></label><label>비밀번호<input name="pw" type="password" required autocomplete="current-password"></label><div><button class="btn wide">로그인</button><p class="cap">처음이라면 <a href="join.html" id="tojoin">회원가입</a>. 비밀번호를 잊었다면 <a href="tel:1551-1649">1551-1649</a>로 전화 주세요.</p></div></form></div></section>')
page('my','내 화면','<section class="s" id="app"></section>'.replace('class="s"','class="s" style="min-height:60vh"'))
page('reviews','이용 후기','<section class="top"><h1>이용 후기</h1><p>이용을 마친 기관만 쓸 수 있습니다.</p></section><section class="s" style="padding-top:0;min-height:40vh" id="app"></section>')
page('admin','관리자','<section class="s" style="min-height:70vh" id="app"></section>')
# ───────── 약관
def doc(k,t,b): page(k,t,f'<section class="s doc"><h1 style="font-size:clamp(32px,3.6vw,54px);color:var(--navy)">{t}</h1>{b}</section>')
def h(t,*p): return f'<h2>{t}</h2>'+''.join(x if x.startswith('<ul') else f'<p>{x}</p>' for x in p)
ul=lambda *a:'<ul>'+''.join(f'<li>{x}</li>' for x in a)+'</ul>'
doc('privacy','개인정보 처리방침','<p>주식회사 고래등은 키즈 연산 회원과 예약 담당자의 개인정보를 아래와 같이 다룹니다.</p>'+h('1. 모으는 정보',ul('회원가입: 기관 구분, 기관명, 담당자 이름, 연락처, 지역(선택), 이메일, 비밀번호(되돌릴 수 없게 바꿔 저장)','예약: 이용일, 타임, 인원, 나이대, 프로그램, 담당자 이름, 연락처, 메모(선택)','호텔 할인 쿠폰: 투숙 날짜, 박 수, 객실 수'),'아이의 이름은 받지 않습니다. 메모에도 아이 이름을 적지 말아 주세요.')+h('2. 쓰는 곳','회원 확인, 예약 접수와 확인 전화, 포인트와 쿠폰 관리, 문의 답변에만 씁니다.')+h('3. 보관 기간','회원 정보는 탈퇴하면 바로 지웁니다. 예약 기록은 탈퇴할 때 담당자 이름, 연락처, 메모를 지우고 기관명과 이용일, 금액만 전자상거래법에 따라 5년 동안 보관합니다.')+h('4. 다른 곳에 주는 일','회원의 정보를 다른 회사에 팔거나 넘기지 않습니다. 회원이 호텔 객실 예약을 부탁한 때에는 예약에 필요한 정보만 동의를 받아 호텔에 전합니다.')+h('5. 지키는 방법','접속은 암호화하고, 비밀번호는 원래 값을 알 수 없게 저장합니다. 여러 번 틀리면 로그인을 잠시 막습니다.')+h('6. 쿠키','로그인을 유지하는 쿠키 하나를 쓰고, 브라우저를 닫으면 사라집니다. 광고 쿠키는 쓰지 않습니다. 지도는 구글 지도를 불러오며 구글의 방침을 따릅니다.')+h('7. 회원의 권리','내 화면에서 정보를 보고 고치고 탈퇴할 수 있습니다. 직접 하기 어려우면 아래로 연락해 주세요.')+h('8. 문의','주식회사 고래등 개인정보 담당, 전화 1551-1649, 이메일 whaleno1@naver.com','개인정보 침해 상담은 개인정보침해신고센터(국번 없이 118)에서도 받습니다.')+h('9. 시행일','2027년 1월 1일부터 적용합니다.'))
doc('terms','이용약관',h('1. 목적','이 약관은 주식회사 고래등이 운영하는 키즈 연산의 예약과 회원 서비스를 이용하는 조건을 정합니다.')+h('2. 회원','유치원, 어린이집, 학원과 그 밖의 어린이 단체가 가입할 수 있습니다. 가입할 때 적은 정보가 바뀌면 내 화면에서 고쳐 주세요.')+h('3. 예약','신청한 예약은 운영팀이 확인해야 확정됩니다. 한 타임에는 한 기관만 받습니다. 확정된 예약을 바꾸면 다시 확인을 거칩니다.')+h('4. 요금','요금은 어린이 수와 고른 패키지, 추가 이벤트로 계산합니다. 견적으로 표시된 항목은 확정하기 전에 금액을 알려 드리고 동의를 받습니다.')+h('5. 취소','예약은 내 화면에서 취소합니다. 비용을 낸 뒤에 취소할 때의 환불 기준은 확정할 때 안내하고 동의를 받습니다.')+h('6. 포인트와 쿠폰','포인트는 이용을 마친 뒤 쌓이고 예약할 때 1포인트를 1원으로 씁니다. 현금으로 바꾸거나 다른 사람에게 넘길 수 없습니다. 적립률과 할인율이 바뀌면 바뀐 뒤의 이용부터 적용하고, 이미 받은 것은 그대로 둡니다. 탈퇴하면 모두 사라집니다.')+h('7. 안전','물놀이는 안전교육을 받고 구명조끼를 입은 뒤에 합니다. 인솔교사는 아이들과 함께 있어야 합니다. 날씨가 위험하면 물놀이를 멈출 수 있습니다.')+h('8. 후기','이용을 마친 기관만 후기를 쓸 수 있습니다. 아이의 이름이나 욕설이 있는 후기는 올리지 않습니다.')+h('9. 시행일','2027년 1월 1일부터 적용합니다.'))
print('ok', V)
