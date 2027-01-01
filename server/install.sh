#!/bin/bash
# 키즈 연산을 비어 있는 room 에 처음 한 번 설치하고 자동 설치를 켠다 (root)
# 사용: bash install.sh room06      자동 설치 끄기: rm /etc/cron.d/kids-auto
# 다른 사이트의 파일과 설정은 읽어 보기만 하고 고치지 않는다. 비밀번호는 화면에 찍지 않는다
set -euo pipefail; umask 077
ROOM="${1:-}"; DOMAIN=kids.busanon.com; D="$(cd "$(dirname "$0")" && pwd)"; C=/etc/kids-auto; BASE="/srv/rooms/$ROOM"; CNF="/etc/rooms/$ROOM.cnf"
say() { echo "[키즈] $*"; }; stop() { say "멈춤: $*"; exit 1; }
[ "$(id -u)" = 0 ] || stop "root 로 실행해 주세요."
[[ "$ROOM" =~ ^room(0[6-9]|10)$ ]] || stop "room06~room10 가운데 하나를 적어 주세요."
for c in git php curl rooms flock runuser; do command -v $c >/dev/null || stop "$c 명령이 없습니다."; done
[ -r "$CNF" ] && [ -d "$BASE/www" ] || stop "$ROOM 이 준비되어 있지 않습니다."
HAS="$(grep -oP '^DOMAIN=\K.*' "/etc/rooms/$ROOM.conf" 2>/dev/null | tr -d "\"' " || true)"
[ -z "$HAS" ] || [ "$HAS" = "$DOMAIN" ] || stop "$ROOM 은 $HAS 가 쓰고 있습니다."
if [ ! -f "$C/room" ]; then [ "$(find "$BASE/www" -type f -size +0 ! -name index.html | wc -l)" = 0 ] || stop "$ROOM 의 www 에 파일이 있습니다."; fi
get() { curl --noproxy '*' -ksS -o /dev/null --max-time 20 -w '%{http_code}' --resolve "$1:443:127.0.0.1" "https://$1/" 2>/dev/null || true; }
OTHERS="goodps.co.kr geumpung.co.kr gangsaon.kr kstudyon.kr busanon.com"
health() { for d in $OTHERS; do echo "$d=$(get "$d")"; done; }
BEFORE="$(health | tr '\n' ' ')"; say "다른 사이트(설치 전): $BEFORE"

install -d -m 700 "$C" /var/lib/kids-auto
CNF="$CNF" ROOM="$ROOM" php -r '
  $pw=null; foreach(file(getenv("CNF"),FILE_IGNORE_NEW_LINES) as $l) if(preg_match("/^\s*(?:password|DB_PASS(?:WORD)?)\s*=\s*(.+?)\s*$/i",$l,$m)) $pw=preg_match("/^([\"\x27])(.*)\\1$/",$m[1],$x)?$x[2]:$m[1];
  if($pw===null) exit(1); $r=getenv("ROOM"); echo "<?php\n"; foreach(["DB_HOST"=>"localhost","DB_NAME"=>$r,"DB_USER"=>$r,"DB_PASS"=>$pw] as $k=>$v) echo "const $k = ".var_export($v,true).";\n";' > "$C/config.local.php" || stop "DB 비밀번호를 읽지 못했습니다."
sql() { php -r 'require $argv[1]; $p=new PDO("mysql:host=".DB_HOST.";dbname=".DB_NAME.";charset=utf8mb4",DB_USER,DB_PASS,[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]); '"$1" "$C/config.local.php"; }
if [ ! -f "$C/room" ]; then [ "$(sql 'echo $p->query("SHOW TABLES")->rowCount();')" = 0 ] || [ "$(sql 'echo count(array_filter($p->query("SHOW TABLES")->fetchAll(PDO::FETCH_COLUMN),fn($t)=>!str_starts_with($t,"kd_")));')" = 0 ] || stop "$ROOM 의 DB 에 다른 표가 있습니다."; fi
echo "$ROOM" > "$C/room"
sql 'foreach(explode(";\n",stream_get_contents(STDIN)) as $q) if(trim($q)!=="") $p->exec($q);' < "$D/schema.sql"
# 관리자 비밀번호는 처음 한 번만 만들어 /root/kids-admin.txt 에 둔다
[ "$(sql 'echo $p->query("SELECT COUNT(*) FROM kd_admin")->fetchColumn();')" != 0 ] || sql '$c="abcdefghjkmnpqrstuvwxyz23456789"; $w=""; while(strlen($w)<14) $w.=$c[random_int(0,strlen($c)-1)]; file_put_contents("/root/kids-admin.txt",$w."\n"); chmod("/root/kids-admin.txt",0600); $p->prepare("INSERT INTO kd_admin VALUES(1,?)")->execute([password_hash($w,PASSWORD_ARGON2ID)]);'

if [ "$HAS" != "$DOMAIN" ]; then say "도메인과 https 연결"; rooms domain "$ROOM" "$DOMAIN" || say "도메인 연결 명령이 오류를 냈습니다. 위 내용을 확인해 주세요."; sleep 2; fi
AFTER="$(health | tr '\n' ' ')"; say "다른 사이트(설치 뒤): $AFTER"; [ "$AFTER" = "$BEFORE" ] || say "주의: 다른 사이트 응답이 달라졌습니다."

install -m 700 "$D/kids-pull" /usr/local/sbin/kids-pull
/usr/local/sbin/kids-pull --retry || true; tail -3 /var/log/kids-auto.log
[ -f /var/lib/kids-auto/done ] || stop "코드를 설치하지 못했습니다. 위 기록을 확인해 주세요."
printf 'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\n*/2 * * * * root /usr/local/sbin/kids-pull >/dev/null 2>&1\n' > /etc/cron.d/kids-auto; chmod 644 /etc/cron.d/kids-auto
printf '/var/log/kids-auto.log {\n  monthly\n  rotate 6\n  missingok\n  notifempty\n}\n' > /etc/logrotate.d/kids-auto
curl -sS --max-time 15 -o /dev/null -w '[키즈] https 인증서 검사 포함 응답 %{http_code}\n' "https://$DOMAIN/" || say "https 인증서가 아직 안 됩니다."
for p in config.local.php server/install.sh .git/HEAD; do echo "$p $(curl -sS -o /dev/null -w '%{http_code} %{size_download}바이트' "https://$DOMAIN/$p" || true)"; done
say "끝. 관리자 비밀번호는 /root/kids-admin.txt 에 있습니다."
