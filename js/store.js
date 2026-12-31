/* 서버(api.php)와 주고받는 부분만 모아 둔 파일. 안 되면 까닭을 담은 Error를 낸다 */
const call = async (f, v) => {
  if (window.demoCall) return demoCall(f, v);
  let r, j;
  try { r = await fetch('api.php', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Kids': '1' }, body: JSON.stringify({ f, v: v || {} }) }); j = await r.json(); }
  catch (e) { throw Error('서버에 연결하지 못했습니다. 잠시 뒤 다시 해 주세요.'); }
  if (!j.ok) { const e = Error(j.msg); e.code = r.status; throw e; }
  return j.v;
};
