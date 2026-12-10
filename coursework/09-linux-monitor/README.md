# 09 · 8bit 실습용 Linux 서버 자동 점검

코디세이 제공 `monitor.sh`의 프로세스, 포트, 방화벽, 자원 수집 함수를 완성했다. 관제 대상은 공식 제공 앱이며 8bit와 같은 Linux 실습 환경에 둔다. 공식 ZIP은 `aicb-hoxzp.17`의 출처와 체크섬으로 확인한다.

제공 `setup.sh`로 실습 서버를 준비한 뒤 관리 계정에서 다음을 실행한다.

```sh
sudo install -d -o agent-dev -g agent-core -m 750 /home/agent-admin/agent-app/bin
sudo install -o agent-dev -g agent-core -m 750 monitor.sh /home/agent-admin/agent-app/bin/monitor.sh
sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh
sudo -u agent-admin crontab -e
```

```cron
* * * * * /home/agent-admin/agent-app/bin/monitor.sh
```

`pgrep -f`는 긴 프로그램 이름을 전체 명령행에서 찾고, `ss`는 지정 포트의 실제 리슨 상태를 확인한다. 프로세스와 포트 실패는 종료 코드 1과 경고 로그를 남긴다. 방화벽은 `agent-admin`에 허용된 조회 명령만 실행하고 상태를 읽을 수 없으면 경고를 남긴다. CPU는 1초 간격 전 시스템 tick의 차이, 메모리는 `MemAvailable`을 제외한 비율, 디스크는 루트 파일시스템 사용률을 기록한다. CPU 20%, 메모리 10%, 루트 디스크 80% 초과는 경고 이력에 남긴다.

파일 잠금으로 수동 실행과 cron의 로그 회전이 겹치지 않게 한다. 다음 행을 더하면 10 MB를 넘을 때 `monitor.log.1`부터 `.9`까지만 보존한다.

[공식 앱, 방화벽, cron, 프로세스 종료 및 CPU 경고 실제 출력](run.md)
