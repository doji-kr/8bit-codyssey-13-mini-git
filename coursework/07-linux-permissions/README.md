# 07 · 8bit 게임 패키지 권한 실습

격리된 Ubuntu 24.04 컨테이너의 `/srv/practice`에서 8bit 게임 매뉴얼과 릴리스 파일을 대상으로 권한을 확인한다.

```sh
docker run --rm --mount "type=bind,source=$PWD/coursework/07-linux-permissions,target=/lab,readonly" \
  ubuntu:24.04 bash -ec 'apt-get -qq update && apt-get -qq install -y procps sudo >/dev/null && bash /lab/practice.sh'
```

| 항목 | 확인 명령 | 실행 결과 |
| --- | --- | --- |
| 그룹 소속·전환 | `id devuser`, `id guestuser`, `whoami` | devuser는 devteam에 속하고 guestuser는 속하지 않는다. |
| 444 파일 삭제 | `stat`, `rm -f`, `test -f` | 디렉터리가 755일 때 삭제됐고 같은 디렉터리가 555일 때 파일이 남았다. |
| 공유 경로 | `cd /srv/practice/shared`, `cat release.txt` | devuser는 쓰기와 읽기에 성공했고 guestuser는 진입이 거부됐다. |
| 프로세스 권한 | `ps -o user:20,pid,comm`, `kill` | learner와 root의 프로세스가 따로 표시됐고 learner의 root 프로세스 신호가 거부됐다. |

| 대상 | 읽기 r | 쓰기 w | 실행 x | 관찰한 모드 |
| --- | --- | --- | --- | --- |
| 파일 | 내용 읽기 | 내용 수정 | 파일 실행 | 444, 644, 700 |
| 디렉터리 | 이름 목록 읽기 | 항목 생성·삭제·이름 변경 | 경로 진입과 항목 조회 | 555, 755, 2770 |

삭제는 상위 디렉터리의 항목을 바꾸므로 그 디렉터리의 쓰기와 탐색 권한에 따라 결과가 달랐다. 같은 오류를 구별할 때는 `stat`에서 대상 종류·소유자·모드를 확인했다. 읽기 실패에는 파일의 r, 실행 실패에는 파일의 x, 진입 실패에는 디렉터리의 x를 복원했다.

[실제 실행 출력과 복구 결과](run.md)
