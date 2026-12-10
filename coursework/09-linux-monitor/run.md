# 격리된 Ubuntu 실행 출력

배치는 일반 실행 사용자인 `agent-admin`과 파일 소유자인 `agent-dev`를 구분했다. 두 번의 수동 측정 뒤 cron에서 일반 로그가 2행에서 3행으로 늘어났다. 앱을 종료하자 종료 코드 1과 경고를 확인했다. CPU 경고는 별도의 격리 실행에서 확인했다.

```text
[1/7] 필요한 패키지
[2/7] 그룹 2개와 계정 3개
[3/7] 기준 디렉토리와 권한
[4/7] 시험 키 파일과 환경 변수 4종
[5/7] 실행 파일 복사
[6/7] 방화벽 (UFW)
Status: active
[6.5/7] cron 서비스
[7/7] 애플리케이션 실행 (agent-admin)
  포트 15034 리슨 중. 실행 로그: /tmp/agent-app.log
준비 끝. 새 셸을 열면 환경 변수 4종이 읽힌다. 확인: id agent-admin / env | grep AGENT_ / tail -3 /tmp/agent-app.log
$ tail -n 8 /tmp/agent-app.log
Agent READY
2026-12-10 12:27:57,266 [INFO] [SafetyGuard] Process priority lowered (nice=10).
2026-12-10 12:27:57,266 [INFO] Agent listening at port 15034
2026-12-10 12:27:57,266 [INFO] === Agent Worker Started ===
2026-12-10 12:27:57,266 [INFO]    > Cycle: 0 -> 256MB/Lv10 -> 0
2026-12-10 12:27:57,266 [INFO] --- Step Info: Mode=UP, CPU Lv=1, Mem=0MB ---
2026-12-10 12:27:57,371 [INFO] [Memory] Increasing... (+25 MB) Total: 25 MB
2026-12-10 12:27:57,372 [INFO] [CPU] Occupy core for 1s (Level 1)
$ ufw status
Status: active

To                         Action      From
--                         ------      ----
20022/tcp                  ALLOW       Anywhere
15034/tcp                  ALLOW       Anywhere
20022/tcp (v6)             ALLOW       Anywhere (v6)
15034/tcp (v6)             ALLOW       Anywhere (v6)

$ runuser -u agent-admin -- monitor.sh
[WARNING] memory 13% exceeds 10%
$ ufw --force disable; runuser -u agent-admin -- monitor.sh
Firewall stopped and disabled on system startup
[WARNING] firewall is inactive or its status cannot be read
[WARNING] memory 13% exceeds 10%
Firewall is active and enabled on system startup
$ cat /var/log/agent-app/monitor.log
[2026-12-10 12:28:00] PID:290 CPU:1% MEM:13% DISK_USED:6%
[2026-12-10 12:28:03] PID:290 CPU:9% MEM:13% DISK_USED:6%
$ configure cron for agent-admin
* * * * * /home/agent-admin/agent-app/bin/monitor.sh
cron log count before=2 after=3
$ terminate test application and run monitor
[WARNING] agent process not found
monitor exit=1
$ tail -n 6 /var/log/agent-app/monitor-warn.log
[2026-12-10 12:28:00] [WARNING] memory 13% exceeds 10%
[2026-12-10 12:28:02] [WARNING] firewall is inactive or its status cannot be read
[2026-12-10 12:28:03] [WARNING] memory 13% exceeds 10%
[2026-12-10 12:29:02] [WARNING] memory 15% exceeds 10%
[2026-12-10 12:29:05] [WARNING] agent process not found
Bounded CPU sampling: Docker guest reports 10 CPUs; 5 workers
[WARNING] CPU 52% exceeds 20%
[WARNING] memory 13% exceeds 10%
[2026-12-10 12:31:17] [WARNING] CPU 52% exceeds 20%
[2026-12-10 12:31:17] PID:291 CPU:52% MEM:13% DISK_USED:6%
```
