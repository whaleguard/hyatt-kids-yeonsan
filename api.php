<?php
/* 키즈 연산 서버 쪽 전부. 화면은 js/store.js 를 거쳐서만 부른다. 비밀값은 config.local.php (저장소에 넣지 않음) */
declare(strict_types=1);
define('KIDS', 1);
date_default_timezone_set('Asia/Seoul');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
ini_set('display_errors', '0');

class Stop extends Exception {}
function no(string $t, int $c = 400): never { throw new Stop($t, $c); }
function out($v): never { echo json_encode(['ok' => true, 'v' => $v], JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE); exit; }
$D = json_decode((string)file_get_contents(__DIR__ . '/data.json'), true);

function db(): PDO {
    static $p; if ($p) return $p;
    require __DIR__ . '/config.local.php';
    return $p = new PDO('mysql:host=' . DB_HOST . ';dbname=' . DB_NAME . ';charset=utf8mb4', DB_USER, DB_PASS, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC, PDO::ATTR_EMULATE_PREPARES => false]);
}
function q(string $s, array $a = []): PDOStatement { $r = db()->prepare($s); $r->execute($a); return $r; }
function row(string $s, array $a = []): ?array { return q($s, $a)->fetch() ?: null; }
function rid(int $n): string { $c = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $r = ''; while (strlen($r) < $n) $r .= $c[random_int(0, 31)]; return $r; }
function tx(callable $f) { db()->beginTransaction(); try { $r = $f(); db()->commit(); return $r; } catch (Throwable $e) { if (db()->inTransaction()) db()->rollBack(); throw $e; } }
function ms(): int { return (int)round(microtime(true) * 1000); }

/* 같은 곳에서 여러 번 틀리면 15분 막기 */
function tries(string $k, int $max, bool $hit = false): void {
    $k = hash('sha256', $k); $t = time();
    if ($hit) { q('INSERT INTO kd_tries(k,n,until) VALUES(?,1,?) ON DUPLICATE KEY UPDATE n=IF(until<?,1,n+1), until=?', [$k, $t + 900, $t, $t + 900]); return; }
    $r = row('SELECT n FROM kd_tries WHERE k=? AND until>=?', [$k, $t]); if ($r && $r['n'] >= $max) no('여러 번 시도해 잠시 막았습니다. 15분 뒤에 다시 해 주세요.', 429);
}
function ip(): string { return $_SERVER['REMOTE_ADDR'] ?? ''; }

function pub(array $m): array {
    $log = q('SELECT n, why, at FROM kd_points WHERE mid=? ORDER BY id DESC', [$m['id']])->fetchAll();
    return ['id' => $m['id'], 'email' => $m['email'], 'type' => $m['type'], 'org' => $m['org'], 'name' => $m['name'], 'tel' => $m['tel'], 'area' => $m['area'], 'at' => $m['at'], 'log' => $log, 'point' => array_sum(array_column($log, 'n'))];
}
function me(bool $lock = false): array { $i = $_SESSION['mid'] ?? ''; $m = $i ? row('SELECT * FROM kd_members WHERE id=?' . ($lock ? ' FOR UPDATE' : ''), [$i]) : null; if (!$m || ($_SESSION['v'] ?? '') !== substr($m['hash'], -12)) no('로그인이 필요합니다.', 401); return $m; }
function login(array $m): void { session_regenerate_id(true); $_SESSION['mid'] = $m['id']; $_SESSION['v'] = substr($m['hash'], -12); }
function admin(): void { $a = $_SESSION['adm'] ?? ''; $h = $a ? row('SELECT hash FROM kd_admin WHERE id=1') : null; if (!$h || $a !== substr($h['hash'], -12)) no('관리자 로그인이 필요합니다.', 401); }
function settings(): array { $r = q('SELECT k, v FROM kd_set')->fetchAll(PDO::FETCH_KEY_PAIR); return ['rate' => (float)($r['rate'] ?? 3), 'hotel' => (float)($r['hotel'] ?? 10)]; }
function balance(string $mid): int { return (int)row('SELECT COALESCE(SUM(n),0) s FROM kd_points WHERE mid=?', [$mid])['s']; }
function pt(string $mid, int $n, string $why): void { if ($n) q('INSERT INTO kd_points(mid,n,why,at) VALUES(?,?,?,?)', [$mid, $n, mb_substr($why, 0, 100), ms()]); }
function coupon(string $mid, string $why): void { q('INSERT INTO kd_coupons(code,mid,why,off,state,at) VALUES(?,?,?,?,?,?)', [rid(8), $mid, $why, settings()['hotel'], 'on', ms()]); }

function s(array $v, string $k, int $max): string { return mb_substr(trim(preg_replace('/[\x00-\x08\x0b-\x1f\x7f]/u', '', (string)($v[$k] ?? '')) ?? ''), 0, $max); }
function person(array $v): array {
    $r = ['type' => s($v, 'type', 20), 'org' => s($v, 'org', 60), 'name' => s($v, 'name', 40), 'tel' => s($v, 'tel', 20), 'area' => s($v, 'area', 40)];
    if (!in_array($r['type'], ['어린이집', '유치원', '학원', '기타 단체'], true)) no('기관 구분을 골라 주세요.');
    if ($r['org'] === '' || $r['name'] === '') no('기관명과 담당자를 적어 주세요.');
    tel($r['tel']); return $r;
}
function tel(string $t): void { if (!preg_match('/^[0-9+\- ]{9,20}$/', $t)) no('연락처를 확인해 주세요.'); }
function newpw($a, $b): string { $a = (string)$a; if (mb_strlen($a) < 8 || strlen($a) > 200) no('비밀번호는 8자 이상으로 정해 주세요.'); if ($a !== (string)$b) no('비밀번호 두 칸이 서로 다릅니다.'); return password_hash($a, PASSWORD_ARGON2ID); }

/* 예약 내용 확인. 금액은 화면이 보낸 값을 쓰지 않고 여기서 계산한다 */
/* 수영과 식사는 식사를 고르고 간식을 더할 수 있다(p는 어린이 한 명마다 더함). 수영과 간식은 값이 정해진 간식 하나가 들어 있다 */
function food(array $v, string $pack): array {
    global $D; $r = ['meal' => '', 'snack' => '', 'p' => 0, 'q' => false]; if ($pack === 'snack') {
        $x = array_column(array_filter($D['snack'], fn($m) => $m['p'] > 0), null, 'n')[(string)($v['snack'] ?? '')] ?? null; if (!$x) no('간식을 골라 주세요.');
        $r['snack'] = $x['n']; return $r;
    }
    if ($pack !== 'swim') return $r;
    foreach (['meal' => '식사를 골라 주세요.', 'snack' => '간식을 확인해 주세요.'] as $k => $msg) {
        $n = (string)($v[$k] ?? ''); if ($k === 'snack' && $n === '') continue;
        $x = array_column($D[$k], null, 'n')[$n] ?? null; if (!$x) no($msg); $r[$k] = $n; $r['p'] += $x['p'] ?? 0; if (($x['p'] ?? 1) === 0) $r['q'] = true; /* p가 0이면 금액 상담 */
    }
    return $r;
}
function savefood(string $id, array $v, string $pack): void { $f = food($v, $pack); q('REPLACE INTO kd_food(id,meal,snack) VALUES(?,?,?)', [$id, $f['meal'], $f['snack']]); }
const BK = 'SELECT b.*, f.meal, f.snack FROM kd_bookings b LEFT JOIN kd_food f ON f.id=b.id';
function booking(array $v): array {
    global $D;
    $d = (string)($v['date'] ?? ''); $sl = (string)($v['slot'] ?? ''); $x = DateTimeImmutable::createFromFormat('!Y-m-d', $d);
    if (!$x || $x->format('Y-m-d') !== $d || !isset($D['slot'][$sl])) no('날짜와 타임을 골라 주세요.');
    if ($x < new DateTimeImmutable('today +7 days') || $x > new DateTimeImmutable('today +13 months') || $x->format('N') > 5 || in_array($x->format('m-d'), $D['hol'], true)) no('예약을 받지 않는 날짜입니다.');
    $kids = (int)($v['kids'] ?? 0); $tea = (int)($v['teachers'] ?? 0);
    if ($kids < 1 || $kids > $D['maxKids']) no("한 타임은 어린이 {$D['maxKids']}명까지입니다.");
    if ($tea < 1 || $tea > 20) no('인솔교사 수를 적어 주세요.');
    $p = array_column($D['pack'], null, 'k')[$v['pack'] ?? ''] ?? null; $g = array_column($D['prog'], null, 'n')[$v['prog'] ?? ''] ?? null;
    if ($p && in_array($p['k'], ['swim', 'snack'], true)) $g = ['n' => $p['n']]; /* 7층 프로그램이 없는 상품 */
    if (!$p || !$g) no('패키지와 프로그램을 골라 주세요.');
    if ($p['k'] !== 'in' && $d < $D['poolFrom']) no('이 날짜에는 수영장을 쓸 수 없습니다.');
    $name = s($v, 'name', 40); $tl = s($v, 'tel', 20); if ($name === '') no('담당자를 적어 주세요.'); tel($tl);
    $ev = array_values(array_filter($D['ev'], fn($e) => in_array($e['n'], (array)($v['events'] ?? []), true)));
    $fd = food($v, $p['k']); $total = ($p['p'] + $fd['p']) * $kids + array_sum(array_column($ev, 'p')); $quote = !$p['p'] || $fd['q'] || !empty($g['q']) || in_array(0, array_column($ev, 'p'), true);
    $use = (int)($v['use'] ?? 0); if ($use < 0 || $use > $total) no('쓸 포인트를 확인해 주세요.');
    return ['date' => $d, 'slot' => $sl, 'kids' => $kids, 'teachers' => $tea, 'age' => s($v, 'age', 20), 'pack' => $p['k'], 'prog' => $g['n'], 'events' => json_encode(array_column($ev, 'n'), JSON_UNESCAPED_UNICODE), 'name' => $name, 'tel' => $tl, 'memo' => s($v, 'memo', 500), 'total' => $total, 'quote' => (int)$quote, 'use_pt' => $use, 'pay' => $total - $use];
}
function bk(array $b): array { $b['events'] = json_decode($b['events'], true) ?: []; $b['quote'] = (bool)$b['quote']; $b['use'] = $b['use_pt']; $b['by'] = $b['by_who']; unset($b['use_pt'], $b['by_who']); return $b; }
function take(array $b, string $id): void { try { q('INSERT INTO kd_slots(date,slot,state,ref) VALUES(?,?,?,?)', [$b['date'], $b['slot'], 'wait', $id]); } catch (PDOException $e) { if (($e->errorInfo[1] ?? 0) == 1062) no('방금 다른 팀이 잡은 타임입니다. 다른 타임을 골라 주세요.', 409); throw $e; } }
function mine(string $id, string $mid): array { $b = row('SELECT * FROM kd_bookings WHERE id=? AND mid=? FOR UPDATE', [$id, $mid]); if (!$b) no('예약을 찾을 수 없습니다.', 404); return $b; }

$API = [
    'settings' => fn() => settings(),
    'session' => function () { try { return pub(me()); } catch (Stop $e) { return null; } },
    'join' => function ($v) {
        tries('join' . ip(), 10); $p = person($v); $e = mb_strtolower(s($v, 'email', 120));
        if (!filter_var($e, FILTER_VALIDATE_EMAIL)) no('이메일을 확인해 주세요.'); if (empty($v['agree'])) no('개인정보 수집에 동의해 주세요.');
        $h = newpw($v['pw'] ?? '', $v['pw2'] ?? ''); tries('join' . ip(), 10, true); $id = 'M' . rid(9);
        return tx(function () use ($p, $e, $h, $id) {
            try { q('INSERT INTO kd_members(id,email,hash,type,org,name,tel,area,at) VALUES(?,?,?,?,?,?,?,?,?)', [$id, $e, $h, $p['type'], $p['org'], $p['name'], $p['tel'], $p['area'], ms()]); }
            catch (PDOException $x) { if (($x->errorInfo[1] ?? 0) == 1062) no('이미 가입한 이메일입니다. 로그인해 주세요.'); throw $x; }
            coupon($id, '가입 선물'); $m = row('SELECT * FROM kd_members WHERE id=?', [$id]); login($m); return pub($m);
        });
    },
    'login' => function ($v) {
        $e = mb_strtolower(s($v, 'email', 120)); tries('in' . ip(), 20); tries('in' . $e, 10);
        $m = row('SELECT * FROM kd_members WHERE email=?', [$e]); $ok = password_verify((string)($v['pw'] ?? ''), $m['hash'] ?? '$argon2id$v=19$m=65536,t=4,p=1$MTIzNDU2Nzg5MDEyMzQ1Ng$l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0l0k');
        if (!$m || !$ok) { tries('in' . ip(), 20, true); tries('in' . $e, 10, true); no('이메일이나 비밀번호가 맞지 않습니다.'); }
        login($m); return pub($m);
    },
    'logout' => function () { unset($_SESSION['mid'], $_SESSION['v']); session_regenerate_id(true); return 1; },
    'saveMe' => function ($v) { $m = me(); $p = person($v); q('UPDATE kd_members SET type=?,org=?,name=?,tel=?,area=? WHERE id=?', [$p['type'], $p['org'], $p['name'], $p['tel'], $p['area'], $m['id']]); return 1; },
    'changePw' => function ($v) { $m = me(); tries('pw' . $m['id'], 10); if (!password_verify((string)($v['old'] ?? ''), $m['hash'])) { tries('pw' . $m['id'], 10, true); no('지금 비밀번호가 맞지 않습니다.'); } $h = newpw($v['pw'] ?? '', $v['pw2'] ?? ''); q('UPDATE kd_members SET hash=? WHERE id=?', [$h, $m['id']]); $m['hash'] = $h; login($m); return 1; },
    'leave' => function ($v) { $m = me(); tries('pw' . $m['id'], 10); if (!password_verify((string)($v['pw'] ?? ''), $m['hash'])) { tries('pw' . $m['id'], 10, true); no('비밀번호가 맞지 않습니다.'); }
        tx(function () use ($m) { if (row("SELECT id FROM kd_bookings WHERE mid=? AND state IN('wait','ok') LIMIT 1", [$m['id']])) no('진행 중인 예약이 있습니다. 예약을 먼저 취소해 주세요.');
            q("UPDATE kd_bookings SET name='탈퇴', tel='', memo='' WHERE mid=?", [$m['id']]); foreach (['coupons', 'points'] as $t) q("DELETE FROM kd_$t WHERE mid=?", [$m['id']]); q('DELETE FROM kd_members WHERE id=?', [$m['id']]); });
        unset($_SESSION['mid'], $_SESSION['v']); return 1; },

    'myBookings' => fn() => array_map('bk', q(BK . ' WHERE b.mid=? ORDER BY b.at DESC', [me()['id']])->fetchAll()),
    'book' => fn($v) => tx(function () use ($v) { $m = me(true); $b = booking($v); if ($b['use_pt'] > balance($m['id'])) no('가진 포인트보다 많이 쓸 수 없습니다.');
        if ((int)row("SELECT COUNT(*) c FROM kd_bookings WHERE mid=? AND state='wait'", [$m['id']])['c'] >= 10) no('확인 중인 예약이 10건 있습니다. 확인이 끝난 뒤에 신청해 주세요.');
        $id = 'K' . substr(str_replace('-', '', $b['date']), 2) . $b['slot'] . rid(4); take($b, $id);
        $r = ['id' => $id, 'mid' => $m['id'], 'type' => $m['type'], 'org' => $m['org']] + $b + ['state' => 'wait', 'at' => ms(), 'got' => 0, 'by_who' => ''];
        q('INSERT INTO kd_bookings(' . implode(',', array_keys($r)) . ') VALUES(' . rtrim(str_repeat('?,', count($r)), ',') . ')', array_values($r)); savefood($id, $v, $b['pack']); pt($m['id'], -$b['use_pt'], '예약에 사용 ' . $id); return bk($r); }),
    'change' => fn($v) => tx(function () use ($v) { $m = me(true); $o = mine((string)($v['id'] ?? ''), $m['id']); if (!in_array($o['state'], ['wait', 'ok'], true)) no('바꿀 수 없는 예약입니다.');
        $b = booking($v); if ($b['use_pt'] > balance($m['id']) + $o['use_pt']) no('가진 포인트보다 많이 쓸 수 없습니다.');
        q('DELETE FROM kd_slots WHERE date=? AND slot=? AND ref=?', [$o['date'], $o['slot'], $o['id']]); take($b, $o['id']); $b['state'] = 'wait';
        q('UPDATE kd_bookings SET ' . implode('=?,', array_keys($b)) . '=? WHERE id=?', [...array_values($b), $o['id']]); savefood($o['id'], $v, $b['pack']); pt($m['id'], $o['use_pt'] - $b['use_pt'], '예약 변경 ' . $o['id']); return bk($b + $o); }),
    'cancel' => fn($v) => tx(function () use ($v) { $m = me(true); $o = mine((string)($v['id'] ?? ''), $m['id']); if (!in_array($o['state'], ['wait', 'ok'], true)) no('취소할 수 없는 예약입니다.');
        q("UPDATE kd_bookings SET state='no', by_who='기관' WHERE id=?", [$o['id']]); q('DELETE FROM kd_slots WHERE ref=?', [$o['id']]); pt($m['id'], $o['use_pt'], '예약 취소로 돌려받음 ' . $o['id']); return 1; }),

    'myCoupons' => fn() => q('SELECT * FROM kd_coupons WHERE mid=? ORDER BY at DESC', [me()['id']])->fetchAll(),
    'askCoupon' => function ($v) { $m = me(); $d = (string)($v['date'] ?? ''); $x = DateTimeImmutable::createFromFormat('!Y-m-d', $d); $n = (int)($v['nights'] ?? 0); $r = (int)($v['rooms'] ?? 0);
        if (!$x || $x->format('Y-m-d') !== $d || $x <= new DateTimeImmutable('today') || $x > new DateTimeImmutable('today +2 years')) no('투숙할 날짜를 내일부터 골라 주세요.'); if ($n < 1 || $n > 30 || $r < 1 || $r > 20) no('박 수와 객실 수를 확인해 주세요.');
        if (!q("UPDATE kd_coupons SET state='req', date=?, nights=?, rooms=? WHERE code=? AND mid=? AND state='on'", [$d, $n, $r, (string)($v['code'] ?? ''), $m['id']])->rowCount()) no('쓸 수 없는 쿠폰입니다.'); return 1; },
    'backCoupon' => function ($v) { if (!q("UPDATE kd_coupons SET state='on', date=NULL, nights=NULL, rooms=NULL WHERE code=? AND mid=? AND state='req'", [(string)($v['code'] ?? ''), me()['id']])->rowCount()) no('되돌릴 수 없는 쿠폰입니다.'); return 1; },

    'reviews' => fn() => q('SELECT id,star,text,org,prog,at FROM kd_reviews WHERE ok=1 ORDER BY at DESC LIMIT 200')->fetchAll(),
    'review' => function ($v) { $m = me(); $b = row("SELECT * FROM kd_bookings WHERE id=? AND mid=? AND state='done'", [(string)($v['id'] ?? ''), $m['id']]); if (!$b) no('이용을 마친 예약에만 후기를 쓸 수 있습니다.'); $t = s($v, 'text', 600); $st = (int)($v['star'] ?? 0); if ($t === '' || $st < 1 || $st > 5) no('별점과 후기를 적어 주세요.');
        q('INSERT INTO kd_reviews(id,mid,star,text,org,prog,ok,at) VALUES(?,?,?,?,?,?,0,?) ON DUPLICATE KEY UPDATE star=VALUES(star), text=VALUES(text), ok=0, at=VALUES(at)', [$b['id'], $m['id'], $st, $t, $m['org'], $b['prog'], ms()]); return 1; },

    'a.session' => function () { try { admin(); return true; } catch (Stop $e) { return false; } },
    'a.login' => function ($v) { tries('adm' . ip(), 10); $a = row('SELECT * FROM kd_admin WHERE id=1'); if (!$a || !password_verify((string)($v['pw'] ?? ''), $a['hash'])) { tries('adm' . ip(), 10, true); no('비밀번호가 맞지 않습니다.'); } session_regenerate_id(true); $_SESSION['adm'] = substr($a['hash'], -12); return 1; },
    'a.logout' => function () { unset($_SESSION['adm']); return 1; },
    'a.pw' => function ($v) { admin(); tries('admpw' . ip(), 10); $a = row('SELECT * FROM kd_admin WHERE id=1'); if (!password_verify((string)($v['old'] ?? ''), $a['hash'])) { tries('admpw' . ip(), 10, true); no('지금 비밀번호가 맞지 않습니다.'); } $h = newpw($v['pw'] ?? '', $v['pw2'] ?? ''); q('UPDATE kd_admin SET hash=? WHERE id=1', [$h]); $_SESSION['adm'] = substr($h, -12); return 1; },
    'a.all' => function () { admin(); return ['bookings' => array_map('bk', q(BK . ' ORDER BY b.date, b.slot')->fetchAll()), 'members' => array_map('pub', q('SELECT * FROM kd_members ORDER BY at DESC')->fetchAll()), 'coupons' => q('SELECT * FROM kd_coupons ORDER BY at DESC')->fetchAll(), 'reviews' => q('SELECT * FROM kd_reviews ORDER BY at DESC')->fetchAll(), 'blocked' => q("SELECT date, slot FROM kd_slots WHERE state='blocked' AND date>=CURDATE() ORDER BY date, slot")->fetchAll(), 'set' => settings()]; },
    'a.state' => fn($v) => tx(function () use ($v) { admin(); $st = (string)($v['state'] ?? ''); $b = row('SELECT * FROM kd_bookings WHERE id=? FOR UPDATE', [(string)($v['id'] ?? '')]); if (!$b || !in_array($st, ['wait' => ['ok', 'no'], 'ok' => ['done', 'no']][$b['state']] ?? [], true)) no('바꿀 수 없는 예약입니다.');
        $m = row('SELECT id FROM kd_members WHERE id=? FOR UPDATE', [$b['mid']]); $got = 0;
        if ($st === 'ok') q("UPDATE kd_slots SET state='ok' WHERE ref=?", [$b['id']]);
        if ($st === 'no') { q('DELETE FROM kd_slots WHERE ref=?', [$b['id']]); if ($m) pt($m['id'], $b['use_pt'], '예약 취소로 돌려받음 ' . $b['id']); }
        if ($st === 'done' && $m) { $got = (int)floor($b['pay'] * settings()['rate'] / 100); pt($m['id'], $got, '이용 적립 ' . $b['id']); coupon($m['id'], '이용 감사'); }
        q('UPDATE kd_bookings SET state=?, got=?, by_who=? WHERE id=?', [$st, $got, $st === 'no' ? '운영팀' : '', $b['id']]); return 1; }),
    'a.block' => function ($v) { admin(); global $D; $d = (string)($v['date'] ?? ''); $sl = (string)($v['slot'] ?? ''); if (!preg_match('/^\d{4}-\d\d-\d\d$/', $d) || !isset($D['slot'][$sl])) no('날짜와 타임을 골라 주세요.');
        if (!empty($v['on'])) { try { q("INSERT INTO kd_slots(date,slot,state,ref) VALUES(?,?,'blocked','')", [$d, $sl]); } catch (PDOException $e) { no('이미 예약이 있거나 마감한 타임입니다.'); } } else if (!q("DELETE FROM kd_slots WHERE date=? AND slot=? AND state='blocked'", [$d, $sl])->rowCount()) no('마감한 타임이 아닙니다.'); return 1; },
    'a.point' => fn($v) => tx(function () use ($v) { admin(); $n = (int)($v['n'] ?? 0); if (!$n || abs($n) > 100000000) no('포인트를 숫자로 적어 주세요. 뺄 때는 앞에 -를 붙입니다.'); $m = row('SELECT id FROM kd_members WHERE id=? FOR UPDATE', [(string)($v['mid'] ?? '')]); if (!$m) no('회원을 찾을 수 없습니다.'); if (balance($m['id']) + $n < 0) no('남은 포인트보다 많이 뺄 수 없습니다.'); pt($m['id'], $n, s($v, 'why', 80) ?: '운영팀 조정'); return 1; }),
    'a.give' => function ($v) { admin(); $m = row('SELECT id FROM kd_members WHERE id=?', [(string)($v['mid'] ?? '')]); if (!$m) no('회원을 찾을 수 없습니다.'); coupon($m['id'], '운영팀 선물'); return 1; },
    'a.coupon' => function ($v) { admin(); $st = ($v['state'] ?? '') === 'used' ? 'used' : 'on'; if (!q("UPDATE kd_coupons SET state=? WHERE code=? AND state='req'", [$st, (string)($v['code'] ?? '')])->rowCount()) no('바꿀 수 없는 쿠폰입니다.'); return 1; },
    'a.review' => function ($v) { admin(); q('UPDATE kd_reviews SET ok=? WHERE id=?', [empty($v['ok']) ? 0 : 1, (string)($v['id'] ?? '')]); return 1; },
    'a.set' => function ($v) { admin(); foreach (['rate', 'hotel'] as $k) { if (!is_numeric($v[$k] ?? null) || $v[$k] < 0 || $v[$k] > 100) no('0부터 100 사이로 적어 주세요.'); q('INSERT INTO kd_set(k,v) VALUES(?,?) ON DUPLICATE KEY UPDATE v=VALUES(v)', [$k, (string)(float)$v[$k]]); } return 1; },
];
$API['slots'] = function () { $r = []; foreach (q('SELECT date, slot, state FROM kd_slots WHERE date>=CURDATE()')->fetchAll() as $x) $r[$x['date'] . '_' . $x['slot']] = $x['state']; return $r ?: new stdClass; };

try {
    /* 다른 사이트에서 몰래 보내는 요청 막기 */
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || ($_SERVER['HTTP_X_KIDS'] ?? '') !== '1') no('잘못된 요청입니다.', 405);
    $raw = (string)file_get_contents('php://input', false, null, 0, 20001); if (strlen($raw) > 20000) no('내용이 너무 깁니다.', 413);
    $in = json_decode($raw, true); $f = is_array($in) ? (string)($in['f'] ?? '') : ''; if (!isset($API[$f])) no('없는 기능입니다.', 404);
    session_name('kids'); session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => ($_SERVER['HTTPS'] ?? '') !== '' || ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https', 'httponly' => true, 'samesite' => 'Lax']); ini_set('session.use_strict_mode', '1'); session_start();
    out($API[$f](is_array($in['v'] ?? null) ? $in['v'] : []));
} catch (Stop $e) { http_response_code($e->getCode() ?: 400); echo json_encode(['ok' => false, 'msg' => $e->getMessage()], JSON_UNESCAPED_UNICODE); }
catch (Throwable $e) { error_log('kids: ' . $e->getMessage()); http_response_code(500); echo json_encode(['ok' => false, 'msg' => '잠시 문제가 생겼습니다. 조금 뒤 다시 해 주세요.'], JSON_UNESCAPED_UNICODE); }
