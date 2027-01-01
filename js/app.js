/* 화면 움직임 전부. 페이지 이름은 body data-p 에 있다 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const won = n => Number(n || 0).toLocaleString('ko-KR') + '원', num = n => Number(n || 0).toLocaleString('ko-KR');
const P = document.body.dataset.p, Q = new URLSearchParams(location.search), app = $('#app');
const iso = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const day = s => { const d = new Date(s + 'T00:00'); return `${d.getFullYear()}년 ${d.getMonth() + 1}월 ${d.getDate()}일 ${'일월화수목금토'[d.getDay()]}요일`; };
const when = t => { const d = new Date(+t); return `${d.getFullYear()}.${d.getMonth() + 1}.${d.getDate()}`; };
const price = p => p.p ? won(p.p) : '금액 상담', SHORT = { swim: 'sw', snack: 'sn' }, hour = (slot, pack) => (SHORT[pack] ? D.slot[slot][SHORT[pack]] : D.slot[slot]).t;
const ST = { wait: '확인 중', ok: '확정', done: '이용 완료', no: '취소' }, CS = { on: '사용 가능', req: '예약 요청 중', used: '사용 완료' };
const tag = s => `<span class="tag ${s === 'ok' || s === 'on' ? 'c' : s === 'no' || s === 'used' ? 'x' : ''}">${ST[s] || CS[s]}</span>`;
let D, SET = { rate: 3, hotel: 10 };
const pop = (t, bad) => { $('.pop')?.remove(); const m = document.createElement('p'); m.className = 'msg pop' + (bad ? ' bad' : ''); m.setAttribute('role', 'status'); m.textContent = t; document.body.append(m); setTimeout(() => m.remove(), bad ? 6000 : 3500); };
const vals = f => Object.fromEntries(new FormData(f));
/* 단추를 두 번 누르지 못하게 하고, 실패하면 까닭을 보여 준다 */
const run = async (b, fn) => { if (b?.disabled) return; if (b) b.disabled = true; try { return await fn(); } catch (e) { pop(e.message, true); if (e.code === 401 && P !== 'admin' && P !== 'login') { mark(null); location.href = 'login.html?next=' + encodeURIComponent(location.pathname.split('/').pop() + location.search); } } finally { if (b) b.disabled = false; } };
const form = (f, fn) => f.addEventListener('submit', e => { e.preventDefault(); const bad = $$('input,select,textarea', f).find(x => !x.checkValidity()); if (bad) { bad.focus(); const n = (bad.closest('label')?.childNodes[0]?.textContent || '').trim(); return pop(bad.validity.valueMissing ? `${n} 칸을 채워 주세요.` : `${n} 칸을 확인해 주세요.`, true); } run($('button:not([type=button])', f), () => fn(vals(f), f)); });
/* 되돌리기 어려운 일은 한 번 더 누르게 한다 */
const sure = (b, t) => { if (b.dataset.sure) return true; const o = b.textContent; b.dataset.sure = 1; b.textContent = t; setTimeout(() => { delete b.dataset.sure; if (b.isConnected) b.textContent = o; }, 4000); return false; };
const next = () => { const n = Q.get('next') || ''; return /^(booking|my)\.html(\?[^#]*)?$/.test(n) ? n : ''; };

if (location.hash === '#admin') location.replace('admin.html');
/* 머리, 영상, 로그인 표시 */
const hd = $('header'), mb = $('#mb');
mb.onclick = () => mb.setAttribute('aria-expanded', hd.classList.toggle('open'));
$('#nv').addEventListener('click', e => { if (e.target.closest('a')) { hd.classList.remove('open'); mb.setAttribute('aria-expanded', false); } });
if (P === 'index') { const f = () => hd.classList.toggle('on', scrollY > 60); addEventListener('scroll', f, { passive: true }); f(); }
const mark = m => { try { m ? localStorage.setItem('kin', '1') : localStorage.removeItem('kin'); } catch (e) {} $('#who').innerHTML = m ? '<a href="my.html">내 화면</a><a href="#" id="out">로그아웃</a>' : '<a href="login.html">로그인</a><a href="join.html">회원가입</a>'; const o = $('#out'); if (o) o.onclick = e => { e.preventDefault(); run(null, async () => { await call('logout'); mark(null); location.href = 'index.html'; }); }; };
try { if (localStorage.getItem('kin')) mark(1); } catch (e) {}
const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const io = new IntersectionObserver(l => l.forEach(x => x.isIntersecting ? !still && x.target.play().catch(() => {}) : x.target.pause()), { threshold: .15 });
$$('[data-v]').forEach(v => { if (still) v.controls = true; io.observe(v); });
$$('[data-copy]').forEach(b => b.onclick = async () => { try { await navigator.clipboard.writeText(b.dataset.copy); pop('주소를 복사했습니다.'); } catch (e) { pop(b.dataset.copy); } });
const sets = () => call('settings').then(s => { SET = s; $$('[data-set]').forEach(x => x.textContent = s[x.dataset.set]); $$('[data-earn]').forEach(x => x.textContent = num(Math.floor(x.dataset.earn * s.rate / 100))); }).catch(() => {});
if ($('[data-set]')) sets();
const data = async () => D ||= await (await fetch('data.json?' + VER)).json();
const soon = () => { const d = new Date(); d.setDate(d.getDate() + 7); return iso(d); };
const open = s => { const d = new Date(s + 'T00:00'); return s >= soon() && d.getDay() % 6 && !D.hol.includes(s.slice(5)); };

if (P === 'index') { $('#find [name=date]').min = soon(); $('#find').addEventListener('submit', e => { $$('input,select', e.target).forEach(x => { if (!x.value) x.disabled = true; }); setTimeout(() => $$('input,select', e.target).forEach(x => x.disabled = false)); }); }

if (P === 'join') form($('#join'), async v => { if (v.pw !== v.pw2) throw Error('비밀번호 두 칸이 서로 다릅니다.'); if (!v.agree) throw Error('이용약관과 개인정보 수집에 동의해 주세요.'); mark(await call('join', v)); location.href = next() || 'my.html?hi=1'; });
if (P === 'login') { if (next()) $('#tojoin').href = 'join.html?next=' + encodeURIComponent(next()); form($('#login'), async v => { mark(await call('login', v)); location.href = next() || 'my.html'; }); }

/* 예약: 새로 신청하기와 고치기(edit)를 같은 화면에서 */
const booking = async () => {
  await data(); const [taken, me] = await Promise.all([call('slots'), call('session')]); mark(me);
  const ed = Q.get('edit'); let old = null, draft = {};
  if (ed) { old = (await call('myBookings')).find(b => b.id === ed && 'wait ok'.includes(b.state)); if (!old) { app.innerHTML = '<p class="big">바꿀 수 있는 예약이 아닙니다.</p><p style="margin-top:20px"><a class="btn" href="my.html">내 화면으로</a></p>'; return; } $('#bt').textContent = '예약 바꾸기'; delete taken[old.date + '_' + old.slot]; draft = { ...old }; }
  else { try { draft = JSON.parse(sessionStorage.getItem('kdraft') || '{}'); } catch (e) {} for (const k of ['date', 'kids', 'prog', 'pack']) if (Q.get(k)) { if (k === 'date' && draft.date !== Q.get(k)) draft.slot = ''; draft[k] = Q.get(k); } }
  const V = { date: '', slot: '', ...draft }; const sp = D.pack.find(p => SHORT[p.k] && p.n === V.prog); if (sp) V.pack = sp.k; if (V.date && !(open(V.date) || old?.date === V.date)) { if (!old) pop('그 날짜는 예약을 받지 않습니다. 다른 날을 골라 주세요.', true); V.date = V.slot = ''; }
  const now = new Date(), last = new Date(now.getFullYear(), now.getMonth() + 12, 1), first = new Date(now.getFullYear(), now.getMonth(), 1);
  let M = V.date ? new Date(V.date + 'T00:00') : new Date(soon() + 'T00:00'); M.setDate(1);
  const S = Object.keys(D.slot), left = s => S.filter(k => !taken[s + '_' + k]).length;
  const progs = D.prog.map(g => `<option value="${g.n}">${g.n}</option>`).join('');
  app.innerHTML = `<div class="cal"><div><div class="ch"><button class="btn m w" type="button" id="pv">이전 달</button><strong id="mt"></strong><button class="btn m w" type="button" id="nx">다음 달</button></div><div class="g" id="g"></div><h3 id="dt" style="margin-top:30px"></h3><div class="sl" id="sl"></div></div>
  <form id="bf" class="f" novalidate>
  <fieldset class="w2"><legend>패키지</legend>${D.pack.map(p => `<label class="ck"><input type="radio" name="pack" value="${p.k}"><span><b>${p.n}</b> ${price(p)}<br>${p.d}</span></label>`).join('')}<p class="cap" id="pn" hidden>이 날짜에는 수영장이 쉬어서 실내 DAY만 됩니다.</p></fieldset>
  <fieldset class="w2" id="ml"><legend>식사</legend><div class="f">${D.meal.map((m, i) => `<label class="ck"><input type="radio" name="meal" value="${m.n}"${i ? '' : ' checked'}><span>${m.n}${m.p ? ' ' + won(m.p) + ' 추가' : ''}</span></label>`).join('')}</div></fieldset>
  <label class="w2" id="nl">간식<select name="snack"></select></label>
  <label class="w2" id="pl">7층 프로그램<select name="prog">${progs}</select></label>
  <label>어린이 수<input name="kids" type="number" min="1" max="${D.maxKids}" required inputmode="numeric"></label><label>인솔교사 수<input name="teachers" type="number" min="1" max="20" required inputmode="numeric"></label>
  <label class="w2">아이들 나이<select name="age">${['만 3세', '만 4세', '만 5세', '초등 저학년', '여러 나이 함께'].map(a => `<option>${a}</option>`).join('')}</select></label>
  <fieldset class="w2"><legend>추가 이벤트</legend><div class="f">${D.ev.map(e => `<label class="ck"><input type="checkbox" name="events" value="${e.n}"><span>${e.n} ${e.p ? won(e.p) : '견적'}</span></label>`).join('')}</div></fieldset>
  <label>담당자<input name="name" required maxlength="40"></label><label>연락처<input name="tel" type="tel" required maxlength="20"></label>
  <label class="w2">메모<textarea name="memo" rows="3" maxlength="500" placeholder="알레르기, 버스 대수, 선생님 식사 인원처럼 미리 알려 줄 것"></textarea></label>
  ${me ? `<label class="w2">포인트 쓰기 (가진 포인트 ${num(me.point + (old?.use || 0))})<input name="use" type="number" min="0" step="1" inputmode="numeric" placeholder="0"></label>` : ''}
  <div class="w2"><div class="sum"><p id="sd"></p><p><strong id="st"></strong><span id="sq"></span></p></div><button class="btn wide" id="ok">${old ? '이대로 바꾸기' : me ? '예약 신청하기' : '로그인하고 신청하기'}</button></div></form></div>`;
  const f = $('#bf'), F = f.elements;
  /* 수영과 간식은 간식 하나가 들어 있고, 수영과 식사는 돈을 더해 고른다 */
  let sk = ''; const snacks = k => { if (sk === k) return; const was = F.snack.value || V.snack; sk = k; F.snack.innerHTML = k === 'snack' ? D.snack.filter(m => m.p).map(m => `<option value="${m.n}">${m.n}</option>`).join('') : '<option value="">안 고름</option>' + D.snack.map(m => `<option value="${m.n}">${m.n}, ${m.p ? '한 명 ' + won(m.p) + ' 추가' : '금액 상담'}</option>`).join(''); F.snack.value = was || ''; if (F.snack.selectedIndex < 0) F.snack.selectedIndex = 0; };
  if (D.meal.some(m => m.n === V.meal)) F.meal.value = V.meal;
  for (const k of ['prog', 'kids', 'teachers', 'age', 'name', 'tel', 'memo', 'use']) if (F[k] && V[k] != null && V[k] !== '') F[k].value = V[k];
  if (!F.prog.value) F.prog.selectedIndex = 0; if (!F.age.value) F.age.selectedIndex = 0;
  if (me) { F.name.value ||= me.name; F.tel.value ||= me.tel; } [].concat(V.events || []).forEach(n => { const c = $$('[name=events]', f).find(x => x.value === n); if (c) c.checked = true; });
  F.pack.value = V.pack || (D.prog.some(g => g.n === V.prog) ? 'pool' : 'swim'); if (!F.pack.value) F.pack.value = 'swim';
  const get = () => ({ ...vals(f), events: $$('[name=events]:checked', f).map(x => x.value), date: V.date, slot: V.slot });
  const sum = () => {
    const noPool = V.date && V.date < D.poolFrom, rs = $$('[name=pack]', f); rs.forEach(r => r.disabled = noPool && r.value !== 'in'); $('#pn').hidden = !noPool; if (noPool && F.pack.value !== 'in') F.pack.value = 'in';
    const sw = F.pack.value === 'swim', sn = F.pack.value === 'snack'; $('#pl').hidden = sw || sn; $('#ml').hidden = !sw; $('#nl').hidden = !sw && !sn; if (sw || sn) snacks(F.pack.value); if (V.date && shown !== F.pack.value) slots();
    const v = get(), p = D.pack.find(x => x.k === v.pack), ev = D.ev.filter(e => v.events.includes(e.n)), k = +v.kids || 0, sx = D.snack.find(m => m.n === v.snack), fd = (sw ? [D.meal.find(m => m.n === v.meal), sx] : sn && sx ? [{ n: sx.n }] : []).filter(Boolean), t = (p.p + fd.reduce((a, m) => a + (m.p || 0), 0)) * k + ev.reduce((a, e) => a + e.p, 0), use = Math.min(+v.use || 0, t), g = SHORT[p.k] ? {} : D.prog.find(x => x.n === v.prog);
    $('#sd').innerHTML = (V.slot ? `${day(V.date)}<br>${D.slot[V.slot].n} ${hour(V.slot, v.pack)}` : '날짜와 타임을 골라 주세요') + (k ? `<br>${p.n} ${k}명` : '') + (fd.length ? '<br>' + fd.map(m => m.n).join(', ') : '');
    $('#st').textContent = p.p || t ? won(t - use) : '금액 상담'; const n = [g.q, ...fd.filter(m => m.p === 0).map(m => `${m.n} 금액은 상담 뒤 안내`), !p.p && `${p.n} 금액은 상담 뒤 안내`, ev.some(e => !e.p) && '마술 공연비는 견적으로 안내', use && `포인트 ${num(use)} 사용`].filter(Boolean); $('#sq').textContent = n.join(', ');
  };
  const cal = () => {
    $('#mt').textContent = `${M.getFullYear()}년 ${M.getMonth() + 1}월`; $('#pv').disabled = M <= first; $('#nx').disabled = M >= last;
    let h = [...'일월화수목금토'].map(x => `<span>${x}</span>`).join('') + '<i></i>'.repeat(M.getDay()); const n = new Date(M.getFullYear(), M.getMonth() + 1, 0).getDate();
    for (let i = 1; i <= n; i++) { const s = iso(new Date(M.getFullYear(), M.getMonth(), i)), o = open(s) || old?.date === s, l = left(s); h += `<button type="button" class="d${o && !l ? ' f' : ''}" data-d="${s}" aria-label="${day(s)}" aria-pressed="${s === V.date}"${o && l ? '' : ' disabled'}>${i}${o ? `<small>${l ? l + '타임' : '마감'}</small>` : ''}</button>`; }
    $('#g').innerHTML = h;
  };
  let shown = '';
  const slots = () => { shown = F.pack.value; $('#dt').textContent = V.date ? day(V.date) : '날짜를 고르면 타임이 나옵니다'; $('#sl').innerHTML = V.date ? S.map(k => { const x = taken[V.date + '_' + k]; return `<button type="button" data-s="${k}" aria-pressed="${V.slot === k}"${x ? ' disabled' : ''}><span>${D.slot[k].n} ${hour(k, shown)}</span><span>${x ? '마감' : V.slot === k ? '고름' : '비어 있음'}</span></button>`; }).join('') : ''; };
  $('#pv').onclick = () => { M.setMonth(M.getMonth() - 1); cal(); }; $('#nx').onclick = () => { M.setMonth(M.getMonth() + 1); cal(); };
  $('#g').onclick = e => { const b = e.target.closest('[data-d]'); if (!b || b.disabled) return; if (V.date !== b.dataset.d) V.slot = ''; V.date = b.dataset.d; cal(); slots(); sum(); };
  $('#sl').onclick = e => { const b = e.target.closest('[data-s]'); if (!b || b.disabled) return; V.slot = b.dataset.s; slots(); sum(); };
  f.addEventListener('input', sum); cal(); slots(); sum();
  form(f, async () => {
    if (!V.slot) { $('#dt').scrollIntoView({ block: 'center' }); throw Error('날짜와 타임을 골라 주세요.'); }
    const v = get();
    if (!me) { sessionStorage.setItem('kdraft', JSON.stringify(v)); location.href = 'login.html?next=booking.html'; return; }
    try { const b = await call(old ? 'change' : 'book', old ? { ...v, id: old.id } : v); sessionStorage.removeItem('kdraft'); location.href = `my.html?${old ? 'changed' : 'done'}=${b.id}`; }
    catch (e) { if (e.code === 409) { const t = await call('slots'); for (const k in taken) delete taken[k]; Object.assign(taken, t); if (old) delete taken[old.date + '_' + old.slot]; V.slot = ''; cal(); slots(); sum(); } throw e; }
  });
};

/* 내 화면 */
const bline = b => `${D.slot[b.slot].n} ${hour(b.slot, b.pack)}, ${D.pack.find(p => p.k === b.pack).n}${SHORT[b.pack] ? '' : ', ' + esc(b.prog)}${b.meal ? '<br>식사: ' + esc(b.meal) : ''}${b.snack ? '<br>간식: ' + esc(b.snack) : ''}<br>어린이 ${b.kids}명, 교사 ${b.teachers}명, ${esc(b.age)}${b.events.length ? '<br>추가: ' + b.events.map(esc).join(', ') : ''}${b.memo ? '<br>메모: ' + esc(b.memo) : ''}<br>금액 <b>${b.pay || b.use ? won(b.pay) : '상담'}</b>${b.use ? ` (포인트 ${num(b.use)} 사용)` : ''}${b.quote ? ', 견적 항목은 따로 안내' : ''}`;
const PER = m => `<label>기관 구분<select name="type">${['유치원', '어린이집', '학원', '기타 단체'].map(x => `<option${x === m.type ? ' selected' : ''}>${x}</option>`).join('')}</select></label><label>기관명<input name="org" required maxlength="60" value="${esc(m.org)}"></label><label>담당자<input name="name" required maxlength="40" value="${esc(m.name)}"></label><label>연락처<input name="tel" type="tel" required maxlength="20" value="${esc(m.tel)}"></label><label class="w2">지역<input name="area" maxlength="40" value="${esc(m.area)}"></label>`;
const PW = '<label class="w2">지금 비밀번호<input name="old" type="password" required autocomplete="current-password"></label><label>새 비밀번호<input name="pw" type="password" required minlength="8" autocomplete="new-password"></label><label>한 번 더<input name="pw2" type="password" required autocomplete="new-password"></label>';
const tabs = (names, cur) => `<div class="tabs" role="tablist">${Object.entries(names).map(([k, n]) => `<button role="tab" data-t="${k}" aria-selected="${k === cur}">${n}</button>`).join('')}</div>`;
const my = async (tab = Q.get('t') || 'b') => {
  await data(); const m = await call('session'); if (!m) { location.href = 'login.html?next=my.html'; return; } mark(m);
  const [bs, cs] = await Promise.all([call('myBookings'), call('myCoupons')]), live = bs.filter(b => 'wait ok'.includes(b.state)).length;
  const B = {
    b: () => `<div class="ls">${bs.map(b => `<div class="it" data-id="${b.id}"><div><h3>${tag(b.state)}${day(b.date)}</h3><p>예약번호 ${b.id}<br>${bline(b)}${b.got ? `<br>이용 적립 ${num(b.got)}포인트` : ''}${b.state === 'no' ? `<br>${esc(b.by)}에서 취소` : ''}</p></div><div class="act">${'wait ok'.includes(b.state) ? `<a class="btn m w" href="booking.html?edit=${b.id}">바꾸기</a><button class="btn m w" data-a="cancel">취소하기</button>` : b.state === 'done' ? '<button class="btn m w" data-a="rv">후기 쓰기</button>' : ''}</div></div>`).join('') || '<p>아직 예약이 없습니다.</p>'}</div><p style="margin-top:22px"><a class="btn" href="booking.html">새 예약 하기</a></p>`,
    p: () => `<p class="lead">1포인트를 1원으로 예약할 때 씁니다. 이용을 마치면 낸 금액의 ${SET.rate}%가 쌓입니다.</p><ul class="log">${m.log.map(l => `<li><span>${esc(l.why)}<br><small>${when(l.at)}</small></span><b class="${l.n > 0 ? 'p' : ''}">${l.n > 0 ? '+' : ''}${num(l.n)}</b></li>`).join('') || '<li>아직 쌓인 포인트가 없습니다.</li>'}</ul>`,
    c: () => cs.map(c => `<div class="cp ${c.state === 'used' ? 'off' : ''}" data-c="${c.code}"><div><b>호텔 객실 ${+c.off}% 할인</b><p>${esc(c.why)}, ${when(c.at)} 받음${c.date ? `<br>${day(c.date)}부터 ${c.nights}박, 객실 ${c.rooms}개` : ''}</p></div><div><code>${c.code}</code><span>${CS[c.state]}</span>${c.state === 'on' ? '<button class="btn m" data-a="use">객실 예약에 쓰기</button>' : c.state === 'req' ? '<button class="btn m w" data-a="back">요청 취소</button>' : ''}</div></div>`).join('') || '<p class="lead">가진 쿠폰이 없습니다.</p>',
    i: () => `<div class="cal" style="margin-top:26px"><div><h3>기관 정보</h3><p class="cap">로그인 이메일 ${esc(m.email)}</p><form id="me" class="f" style="margin-top:14px" novalidate>${PER(m)}<div class="w2"><button class="btn">저장</button></div></form></div><div><h3>비밀번호 바꾸기</h3><form id="pw" class="f" style="margin-top:14px" novalidate>${PW}<div class="w2"><button class="btn">바꾸기</button></div></form><h3 style="margin-top:44px">탈퇴</h3><p class="cap">포인트 ${num(m.point)}과 쿠폰이 모두 사라지고 되돌릴 수 없습니다.</p><form id="lv" class="f" style="margin-top:10px" novalidate><label class="w2">비밀번호<input name="pw" type="password" required autocomplete="current-password"></label><div class="w2"><button class="btn w">탈퇴하기</button></div></form></div></div>`
  };
  const N = { b: '예약', p: '포인트', c: '호텔 할인 쿠폰', i: '기관 정보' }; if (!N[tab]) tab = 'b';
  const note = Q.get('hi') ? '가입했습니다. 호텔 객실 할인 쿠폰 한 장을 넣어 드렸습니다.' : Q.get('done') ? `예약을 신청했습니다. 예약번호는 ${Q.get('done')}입니다. 운영팀이 확인하고 전화드립니다.` : Q.get('changed') ? '예약을 바꿨습니다. 운영팀이 다시 확인합니다.' : '';
  app.innerHTML = `<h1 style="font-size:clamp(32px,3.8vw,58px);color:var(--navy)">${esc(m.org)}</h1><p class="lead">${esc(m.name)} 담당자님</p>${note ? `<p class="msg">${esc(note)}</p>` : ''}<div class="wal"><div>포인트<b>${num(m.point)}</b></div><div>쓸 수 있는 쿠폰<b>${cs.filter(c => c.state === 'on').length}장</b></div><div>진행 중인 예약<b>${live}건</b></div><div>이용 완료<b>${bs.filter(b => b.state === 'done').length}회</b></div></div>${tabs(N, tab)}<div>${B[tab]()}</div>`;
  const go = t => { Q.forEach((_, k) => Q.delete(k)); ['hi', 'done', 'changed'].forEach(k => Q.delete(k)); history.replaceState(0, '', 'my.html?t=' + (t || tab)); return my(t || tab); };
  $('.tabs').onclick = e => { const b = e.target.closest('[data-t]'); if (b) run(null, () => go(b.dataset.t)); };
  app.onclick = e => {
    const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a, id = b.closest('[data-id]')?.dataset.id, code = b.closest('[data-c]')?.dataset.c;
    if (a === 'cancel' && sure(b, '정말 취소')) run(b, async () => { await call('cancel', { id }); pop('예약을 취소했습니다.'); await go(); });
    if (a === 'back') run(b, async () => { await call('backCoupon', { code }); pop('쿠폰을 되돌렸습니다.'); await go(); });
    if (a === 'use') { b.disabled = true; const f = document.createElement('form'); f.className = 'f'; f.noValidate = true; const t = new Date(); t.setDate(t.getDate() + 1); f.innerHTML = `<label class="w2">묵을 날<input type="date" name="date" min="${iso(t)}" required></label><label>박 수<input type="number" name="nights" min="1" max="30" value="1" required></label><label>객실 수<input type="number" name="rooms" min="1" max="20" value="1" required></label><div class="w2"><button class="btn m">이 쿠폰으로 요청하기</button></div>`; b.closest('.cp').append(f); form(f, async v => { await call('askCoupon', { ...v, code }); pop('요청했습니다. 운영팀이 객실을 확인하고 전화드립니다.'); await go(); }); }
    if (a === 'rv') { b.disabled = true; const f = document.createElement('form'); f.className = 'f'; f.noValidate = true; f.style.gridColumn = '1/-1'; f.innerHTML = `<label>별점<select name="star">${[5, 4, 3, 2, 1].map(n => `<option value="${n}">${n}점</option>`).join('')}</select></label><label class="w2">후기<textarea name="text" rows="4" maxlength="600" required placeholder="아이 이름은 적지 말아 주세요"></textarea></label><div class="w2"><button class="btn m">후기 올리기</button></div>`; b.closest('.it').append(f); form(f, async v => { await call('review', { ...v, id }); pop('고맙습니다. 운영팀이 확인하면 후기에 올라갑니다.'); await go(); }); }
  };
  if (tab === 'i') { form($('#me'), async v => { await call('saveMe', v); pop('저장했습니다.'); await go(); }); form($('#pw'), async (v, f) => { if (v.pw !== v.pw2) throw Error('새 비밀번호 두 칸이 서로 다릅니다.'); await call('changePw', v); f.reset(); pop('비밀번호를 바꿨습니다.'); }); form($('#lv'), async (v, f) => { if (!sure($('button', f), '정말 탈퇴')) return; await call('leave', v); mark(null); location.href = 'index.html'; }); }
};

const star = n => '★'.repeat(n) + '☆'.repeat(5 - n);
const reviews = async () => { const l = await call('reviews'); app.innerHTML = `<div class="ls" style="margin:0">${l.map(r => `<div class="it"><div><h3>${esc(r.org)}</h3><p>${esc(r.prog)}, ${when(r.at)}</p><p style="color:var(--ink);font-size:18px;margin-top:8px;white-space:pre-line">${esc(r.text)}</p></div><span class="stars" aria-label="${r.star}점">${star(r.star)}</span></div>`).join('') || '<p>아직 올라온 후기가 없습니다.</p>'}</div>`; };

/* 관리자 */
const admin = async (tab = Q.get('t') || 'b') => {
  await data();
  if (!await call('a.session')) { app.innerHTML = '<div class="box" style="max-width:480px"><h1>관리자</h1><form id="al" class="f" style="grid-template-columns:1fr" novalidate><label>비밀번호<input name="pw" type="password" required autocomplete="current-password"></label><button class="btn wide">들어가기</button></form></div>'; form($('#al'), async v => { await call('a.login', v); await admin(tab); }); return; }
  const A = await call('a.all'), M = Object.fromEntries(A.members.map(m => [m.id, m])), wait = A.bookings.filter(b => b.state === 'wait').length, req = A.coupons.filter(c => c.state === 'req').length, rv = A.reviews.filter(r => !+r.ok).length;
  const N = { b: `예약${wait ? ` (${wait})` : ''}`, s: '타임 마감', m: '회원', c: `쿠폰${req ? ` (${req})` : ''}`, r: `후기${rv ? ` (${rv})` : ''}`, o: '설정' }; if (!N[tab]) tab = 'b';
  const f = Q.get('f') || 'all', bs = A.bookings.filter(b => f === 'all' || b.state === f).sort((a, b) => (b.state === 'wait') - (a.state === 'wait') || (a.date + a.slot).localeCompare(b.date + b.slot));
  const mon = iso(new Date()).slice(0, 7), pay = A.bookings.filter(b => b.date.startsWith(mon) && 'ok done'.includes(b.state)).reduce((a, b) => a + b.pay, 0);
  const B = {
    b: () => `<div class="bar"><label>보기<select id="bf">${[['all', '모두'], ...Object.entries(ST)].map(([k, n]) => `<option value="${k}"${k === f ? ' selected' : ''}>${n}</option>`).join('')}</select></label></div><div class="ls">${bs.map(b => `<div class="it" data-id="${b.id}"><div><h3>${tag(b.state)}${day(b.date)}, ${esc(b.org)}</h3><p>${b.id}, ${esc(b.type)}<br>${bline(b)}<br>담당 ${esc(b.name)} ${b.tel ? `<a href="tel:${esc(b.tel)}">${esc(b.tel)}</a>` : ''}${b.by ? `<br>${esc(b.by)}에서 취소` : ''}</p></div><div class="act">${b.state === 'wait' ? '<button class="btn m" data-st="ok">확정</button>' : b.state === 'ok' ? '<button class="btn m" data-st="done">이용 완료</button>' : ''}${'wait ok'.includes(b.state) ? '<button class="btn m w" data-st="no">취소</button>' : ''}</div></div>`).join('') || '<p>예약이 없습니다.</p>'}</div>`,
    s: () => `<p class="lead">호텔 행사나 점검이 있는 타임을 막아 둡니다.</p><form id="bl" class="bar" novalidate><label>날짜<input type="date" name="date" required min="${iso(new Date())}"></label><label>타임<select name="slot">${Object.entries(D.slot).map(([k, s]) => `<option value="${k}">${s.n} ${s.t}</option>`).join('')}</select></label><button class="btn">마감하기</button></form><div class="ls">${A.blocked.map(x => `<div class="it"><h3>${day(x.date)} ${D.slot[x.slot].n}</h3><button class="btn m w" data-un="${x.date}_${x.slot}">다시 열기</button></div>`).join('') || '<p>마감한 타임이 없습니다.</p>'}</div>`,
    m: () => `<div class="bar"><label>찾기<input id="ms" placeholder="기관명, 담당자, 연락처"></label></div><div class="ls">${A.members.map(m => `<div class="it" data-m="${m.id}" data-k="${esc([m.org, m.name, m.tel, m.email].join(' ').toLowerCase())}"><div><h3>${esc(m.org)}</h3><p>${esc(m.type)}, ${esc(m.area || '지역 없음')}, ${when(m.at)} 가입<br>${esc(m.name)} <a href="tel:${esc(m.tel)}">${esc(m.tel)}</a>, ${esc(m.email)}<br>포인트 <b>${num(m.point)}</b>, 예약 ${A.bookings.filter(b => b.mid === m.id).length}건, 쿠폰 ${A.coupons.filter(c => c.mid === m.id).length}장</p></div><form class="act pf" novalidate style="align-items:end"><label style="width:120px">포인트<input name="n" type="number" required placeholder="5000"></label><label style="width:170px">까닭<input name="why" maxlength="80"></label><button class="btn m">넣기</button><button class="btn m w" type="button" data-give>쿠폰 주기</button></form></div>`).join('') || '<p>회원이 없습니다.</p>'}</div>`,
    c: () => `<div class="ls">${[...A.coupons].sort((a, b) => (b.state === 'req') - (a.state === 'req')).map(c => `<div class="it" data-c="${c.code}"><div><h3>${tag(c.state)}${c.code}</h3><p>${esc(M[c.mid]?.org)}, ${+c.off}% 할인, ${esc(c.why)}${c.date ? `<br>${day(c.date)}부터 ${c.nights}박, 객실 ${c.rooms}개<br>담당 ${esc(M[c.mid]?.name)} <a href="tel:${esc(M[c.mid]?.tel)}">${esc(M[c.mid]?.tel)}</a>` : ''}</p></div><div class="act">${c.state === 'req' ? '<button class="btn m" data-cs="used">객실 예약 완료</button><button class="btn m w" data-cs="on">쿠폰 돌려주기</button>' : ''}</div></div>`).join('') || '<p>쿠폰이 없습니다.</p>'}</div>`,
    r: () => `<div class="ls">${A.reviews.map(r => `<div class="it"><div><h3>${esc(r.org)} <span class="stars">${star(r.star)}</span></h3><p>${esc(r.prog)}, ${when(r.at)}, ${+r.ok ? '올라가 있음' : '아직 안 올림'}</p><p style="color:var(--ink);white-space:pre-line">${esc(r.text)}</p></div><button class="btn m ${+r.ok ? 'w' : ''}" data-rv="${r.id}" data-ok="${+r.ok ? 0 : 1}">${+r.ok ? '내리기' : '올리기'}</button></div>`).join('') || '<p>후기가 없습니다.</p>'}</div>`,
    o: () => `<div class="cal" style="margin-top:26px"><div><h3>포인트와 할인</h3><form id="se" class="f" style="margin-top:14px" novalidate><label>포인트 적립 %<input name="rate" type="number" min="0" max="100" step="0.1" required value="${A.set.rate}"></label><label>호텔 할인 %<input name="hotel" type="number" min="0" max="100" step="0.1" required value="${A.set.hotel}"></label><p class="cap w2">바꾼 뒤의 이용과 새로 주는 쿠폰부터 적용됩니다.</p><div class="w2"><button class="btn">저장</button></div></form></div><div><h3>관리자 비밀번호</h3><form id="ap" class="f" style="margin-top:14px" novalidate>${PW}<div class="w2"><button class="btn">바꾸기</button></div></form></div></div>`
  };
  app.innerHTML = `<div class="ch"><h1 style="font-size:clamp(32px,3.4vw,50px);color:var(--navy)">관리자</h1><button class="btn m w" id="ao">나가기</button></div><div class="wal"><div>확인할 예약<b>${wait}건</b></div><div>확정된 예약<b>${A.bookings.filter(b => b.state === 'ok').length}건</b></div><div>회원<b>${A.members.length}곳</b></div><div>이번 달 확정 금액<b>${won(pay)}</b></div></div>${tabs(N, tab)}<div>${B[tab]()}</div>`;
  const go = t => { if (t) tab = t; history.replaceState(0, '', `admin.html?t=${tab}&f=${Q.get('f') || 'all'}`); return admin(tab); };
  const act = (b, fn, v, t) => run(b, async () => { await call(fn, v); pop(t); await go(); });
  $('.tabs').onclick = e => { const b = e.target.closest('[data-t]'); if (b) run(null, () => go(b.dataset.t)); };
  $('#ao').onclick = e => run(e.target, async () => { await call('a.logout'); await admin('b'); });
  app.onclick = e => {
    const b = e.target.closest('button'); if (!b) return; const s = b.dataset;
    if (s.st) { if (s.st === 'ok' || sure(b, s.st === 'no' ? '정말 취소' : '정말 완료')) act(b, 'a.state', { id: b.closest('[data-id]').dataset.id, state: s.st }, s.st === 'ok' ? '확정했습니다.' : s.st === 'done' ? '이용 완료로 바꾸고 포인트와 쿠폰을 넣었습니다.' : '취소했습니다.'); }
    if (s.un) act(b, 'a.block', { date: s.un.slice(0, 10), slot: s.un.slice(11), on: 0 }, '다시 열었습니다.');
    if ('give' in s) act(b, 'a.give', { mid: b.closest('[data-m]').dataset.m }, '쿠폰을 넣었습니다.');
    if (s.cs) act(b, 'a.coupon', { code: b.closest('[data-c]').dataset.c, state: s.cs }, s.cs === 'used' ? '사용 완료로 바꿨습니다.' : '쿠폰을 돌려줬습니다.');
    if (s.rv) act(b, 'a.review', { id: s.rv, ok: +s.ok }, +s.ok ? '올렸습니다.' : '내렸습니다.');
  };
  if (tab === 'b') $('#bf').onchange = e => { Q.set('f', e.target.value); run(null, () => go()); };
  if (tab === 's') form($('#bl'), async v => { await call('a.block', { ...v, on: 1 }); pop('마감했습니다.'); await go(); });
  if (tab === 'm') { $('#ms').oninput = e => $$('[data-m]').forEach(x => x.hidden = !x.dataset.k.includes(e.target.value.trim().toLowerCase())); $$('.pf').forEach(f => form(f, async v => { await call('a.point', { ...v, mid: f.closest('[data-m]').dataset.m }); pop('포인트를 바꿨습니다.'); await go(); })); }
  if (tab === 'o') { form($('#se'), async v => { await call('a.set', v); pop('저장했습니다.'); await go(); }); form($('#ap'), async (v, f) => { if (v.pw !== v.pw2) throw Error('새 비밀번호 두 칸이 서로 다릅니다.'); await call('a.pw', v); f.reset(); pop('비밀번호를 바꿨습니다.'); }); }
};
const PAGE = { booking, my: async () => { await sets(); await my(); }, reviews, admin }[P];
if (PAGE) PAGE().catch(e => { if (e.code === 401 && P !== 'admin') { mark(null); location.href = 'login.html?next=' + encodeURIComponent(P + '.html' + location.search); return; } app.innerHTML = `<p class="big">${esc(e.message)}</p><p style="margin-top:20px"><button class="btn" onclick="location.reload()">다시 불러오기</button></p>`; });
else if (P !== 'login' && P !== 'join') { try { if (localStorage.getItem('kin')) call('session').then(mark).catch(() => {}); } catch (e) {} }
