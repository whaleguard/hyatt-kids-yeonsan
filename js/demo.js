/* 서버 없이 보는 github.io 에서만 쓰는 연습용. api.php 와 같은 규칙을 이 브라우저 안에서만 흉내 낸다. 실제 주소에서는 불러오지 않는다 */
{
  const no = (t, c = 400) => { const e = Error(t); e.code = c; throw e; }, rid = n => Array.from(crypto.getRandomValues(new Uint8Array(n)), x => 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'[x % 32]).join('');
  const sha = async s => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('kids' + s))), x => x.toString(16).padStart(2, '0')).join('');
  let S, C; const save = () => localStorage.setItem('kdemo2', JSON.stringify(S)), bal = m => S.points.filter(p => p.mid === m).reduce((a, p) => a + p.n, 0);
  const pub = m => { const log = S.points.filter(p => p.mid === m.id).reverse(), { hash, ...r } = m; return { ...r, log, point: bal(m.id) }; };
  const me = () => S.members.find(m => m.id === S.mid) || no('로그인이 필요합니다.', 401), adm = () => S.adm || no('관리자 로그인이 필요합니다.', 401);
  const pt = (mid, n, why) => n && S.points.push({ mid, n, why, at: Date.now() }), cp = (mid, why) => S.coupons.unshift({ code: rid(8), mid, why, off: S.set.hotel, state: 'on', date: null, nights: null, rooms: null, at: Date.now() });
  const tel = t => /^[0-9+\- ]{9,20}$/.test(t || '') || no('연락처를 확인해 주세요.'), npw = async v => { if ((v.pw || '').length < 8) no('비밀번호는 8자 이상으로 정해 주세요.'); if (v.pw !== v.pw2) no('비밀번호 두 칸이 서로 다릅니다.'); return sha(v.pw); };
  const person = v => { if (!v.org?.trim() || !v.name?.trim()) no('기관명과 담당자를 적어 주세요.'); tel(v.tel); return { type: v.type, org: v.org.trim(), name: v.name.trim(), tel: v.tel, area: v.area || '' }; };
  const live = b => b.state === 'wait' || b.state === 'ok', slots = () => Object.fromEntries([...S.blocked.map(x => [x.date + '_' + x.slot, 'blocked']), ...S.bookings.filter(live).map(b => [b.date + '_' + b.slot, b.state])]);
  const make = (v, old) => {
    const m = me(), k = +v.kids | 0, t = +v.teachers | 0, p = C.pack.find(x => x.k === v.pack), g = C.prog.find(x => x.n === v.prog); if (!v.date || !C.slot[v.slot]) no('날짜와 타임을 골라 주세요.');
    if (k < 1 || k > C.maxKids) no(`한 타임은 어린이 ${C.maxKids}명까지입니다.`); if (t < 1 || t > 20) no('인솔교사 수를 적어 주세요.'); if (!p || !g) no('패키지와 프로그램을 골라 주세요.'); if (p.k === 'pool' && v.date < C.poolFrom) no('이 날짜에는 물놀이 DAY를 예약할 수 없습니다.'); if (!v.name) no('담당자를 적어 주세요.'); tel(v.tel);
    const s = slots(); if (old) delete s[old.date + '_' + old.slot]; if (s[v.date + '_' + v.slot]) no('방금 다른 팀이 잡은 타임입니다. 다른 타임을 골라 주세요.', 409);
    const ev = C.ev.filter(e => (v.events || []).includes(e.n)), total = p.p * k + ev.reduce((a, e) => a + e.p, 0), use = +v.use | 0; if (use < 0 || use > total) no('쓸 포인트를 확인해 주세요.'); if (use > bal(m.id) + (old?.use || 0)) no('가진 포인트보다 많이 쓸 수 없습니다.');
    return { date: v.date, slot: v.slot, kids: k, teachers: t, age: v.age, pack: p.k, prog: g.n, events: ev.map(e => e.n), name: v.name, tel: v.tel, memo: v.memo || '', total, quote: !!g.q || ev.some(e => !e.p), use, pay: total - use };
  };
  const mine = id => S.bookings.find(b => b.id === id && b.mid === me().id && live(b)) || no('바꿀 수 없는 예약입니다.'), cou = (code, st) => S.coupons.find(c => c.code === code && st.includes(c.state)) || no('쓸 수 없는 쿠폰입니다.');
  const API = {
    settings: () => S.set, slots, session: () => S.mid && S.members.some(m => m.id === S.mid) ? pub(me()) : null,
    join: async v => { const p = person(v), email = (v.email || '').trim().toLowerCase(); if (!/^\S+@\S+\.\S+$/.test(email)) no('이메일을 확인해 주세요.'); const hash = await npw(v); if (S.members.some(m => m.email === email)) no('이미 가입한 이메일입니다. 로그인해 주세요.'); const m = { id: 'M' + rid(9), email, hash, ...p, at: Date.now() }; S.members.unshift(m); S.mid = m.id; cp(m.id, '가입 선물'); return pub(m); },
    login: async v => { const h = await sha(v.pw || ''), m = S.members.find(m => m.email === (v.email || '').trim().toLowerCase() && m.hash === h) || no('이메일이나 비밀번호가 맞지 않습니다.'); S.mid = m.id; return pub(m); },
    logout: () => { S.mid = ''; }, saveMe: v => { Object.assign(me(), person(v)); }, changePw: async v => { const m = me(); if (await sha(v.old) !== m.hash) no('지금 비밀번호가 맞지 않습니다.'); m.hash = await npw(v); },
    leave: async v => { const m = me(); if (await sha(v.pw) !== m.hash) no('비밀번호가 맞지 않습니다.'); if (S.bookings.some(b => b.mid === m.id && live(b))) no('진행 중인 예약이 있습니다. 예약을 먼저 취소해 주세요.'); S.bookings.filter(b => b.mid === m.id).forEach(b => Object.assign(b, { name: '탈퇴', tel: '', memo: '' })); for (const k of ['points', 'coupons']) S[k] = S[k].filter(x => x.mid !== m.id); S.members = S.members.filter(x => x !== m); S.mid = ''; },
    myBookings: () => S.bookings.filter(b => b.mid === me().id).sort((a, b) => b.at - a.at), myCoupons: () => S.coupons.filter(c => c.mid === me().id),
    book: v => { const m = me(), b = make(v), id = 'K' + b.date.replaceAll('-', '').slice(2) + b.slot + rid(4), r = { id, mid: m.id, type: m.type, org: m.org, ...b, state: 'wait', at: Date.now(), got: 0, by: '' }; S.bookings.push(r); pt(m.id, -b.use, '예약에 사용 ' + id); return r; },
    change: v => { const o = mine(v.id), b = make(v, o); pt(o.mid, o.use - b.use, '예약 변경 ' + o.id); return Object.assign(o, b, { state: 'wait' }); },
    cancel: v => { const o = mine(v.id); o.state = 'no'; o.by = '기관'; pt(o.mid, o.use, '예약 취소로 돌려받음 ' + o.id); },
    askCoupon: v => { me(); const c = cou(v.code, ['on']); Object.assign(c, { state: 'req', date: v.date, nights: +v.nights, rooms: +v.rooms }); }, backCoupon: v => { Object.assign(cou(v.code, ['req']), { state: 'on', date: null, nights: null, rooms: null }); },
    reviews: () => S.reviews.filter(r => r.ok), review: v => { const b = S.bookings.find(b => b.id === v.id && b.mid === me().id && b.state === 'done') || no('이용을 마친 예약에만 후기를 쓸 수 있습니다.'); S.reviews = S.reviews.filter(r => r.id !== v.id); S.reviews.unshift({ id: b.id, star: +v.star, text: v.text, org: b.org, prog: b.prog, ok: 0, at: Date.now() }); },
    'a.session': () => !!S.adm, 'a.login': v => { S.adm = 1; }, 'a.logout': () => { S.adm = 0; }, 'a.pw': () => { adm(); no('비밀번호 바꾸기는 실제 서버에서 됩니다.'); },
    'a.all': () => { adm(); return { ...S, members: S.members.map(pub) }; },
    'a.state': v => { adm(); const b = S.bookings.find(b => b.id === v.id); if (!b || !live(b)) no('바꿀 수 없는 예약입니다.'); b.state = v.state; if (v.state === 'no') { b.by = '운영팀'; pt(b.mid, b.use, '예약 취소로 돌려받음 ' + b.id); } if (v.state === 'done') { b.got = Math.floor(b.pay * S.set.rate / 100); pt(b.mid, b.got, '이용 적립 ' + b.id); cp(b.mid, '이용 감사'); } },
    'a.block': v => { adm(); if (+v.on) { if (slots()[v.date + '_' + v.slot]) no('이미 예약이 있거나 마감한 타임입니다.'); S.blocked.push({ date: v.date, slot: v.slot }); } else S.blocked = S.blocked.filter(x => x.date !== v.date || x.slot !== v.slot); },
    'a.point': v => { adm(); const n = +v.n | 0; if (!n) no('포인트를 숫자로 적어 주세요. 뺄 때는 앞에 -를 붙입니다.'); if (bal(v.mid) + n < 0) no('남은 포인트보다 많이 뺄 수 없습니다.'); pt(v.mid, n, v.why || '운영팀 조정'); },
    'a.give': v => { adm(); cp(v.mid, '운영팀 선물'); }, 'a.coupon': v => { adm(); cou(v.code, ['req']).state = v.state; }, 'a.review': v => { adm(); S.reviews.find(r => r.id === v.id).ok = +v.ok; },
    'a.set': v => { adm(); S.set = { rate: +v.rate, hotel: +v.hotel }; }
  };
  window.demoCall = async (f, v) => { C ||= await (await fetch('data.json')).json(); S = { members: [], bookings: [], coupons: [], reviews: [], points: [], blocked: [], set: { rate: 3, hotel: 10 }, mid: '', adm: 0, ...JSON.parse(localStorage.getItem('kdemo2') || '{}') }; const r = await API[f](v || {}); save(); return JSON.parse(JSON.stringify(r === undefined ? 1 : r)); };
}
