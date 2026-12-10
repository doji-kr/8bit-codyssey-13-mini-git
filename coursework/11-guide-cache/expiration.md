# 12 · 캐시 상한과 만료

11번과 같은 `main.py`로 실행한다. 세 자료구조 파일은 11번 구현을 재사용한다. `GET`과 성공한 `SET`은 해당 키의 사용 순서를 갱신한다. 입력 명령을 처리하기 전에 단조 시계로 최소 힙의 만료 시각을 확인한다. 별도 백그라운드 작업을 두지 않아도 CLI에서 조회나 메모리 집계를 하기 전에 만료가 반영된다.

만료 이벤트는 키가 등록된 노드와 해당 만료 설정의 세대를 갖는다. 덮어쓰기·삭제로 바뀐 노드 또는 다시 설정한 만료보다 오래된 이벤트는 무시한다. 메모리 상한에는 UTF-8로 인코딩한 키와 값만 집계하며, 만료 제거와 LRU 제거를 별도로 기록한다.

```text
$ python3 coursework/11-guide-cache/verify_limits.py
mini-redis> CONFIG SET maxmemory 4
OK
mini-redis> SET A 1
OK
mini-redis> SET B 2
OK
mini-redis> GET A
"1"
mini-redis> SET C 3
OK
mini-redis> INFO memory
used_memory:4
maxmemory:4
evicted_keys:1
mini-redis> GET B
(nil)
mini-redis> GET A
"1"
mini-redis> GET C
"3"
mini-redis> SET C very-long
(error) OOM command not allowed when used_memory > 'maxmemory'
mini-redis> GET C
"3"
mini-redis> CONFIG SET maxmemory -1
(error) ERR value is not an integer or out of range
mini-redis> CONFIG SET maxmemory 0
OK
mini-redis> EXPIRE A 3
(integer) 1
mini-redis> TTL A
(integer) 3
mini-redis> TTL C
(integer) -1
mini-redis> TTL B
(integer) -2
Deterministic clock -> 3 seconds
mini-redis> GET A
(nil)
mini-redis> INFO memory
used_memory:2
maxmemory:0
evicted_keys:1
mini-redis> EXPIRE C 2
(integer) 1
mini-redis> SET C new
OK
mini-redis> TTL C
(integer) -1
mini-redis> EXPIRE C 3
(integer) 1
mini-redis> EXPIRE C 5
(integer) 1
Deterministic clock -> 6 seconds
mini-redis> GET C
"new"
mini-redis> TTL C
(integer) 2
mini-redis> EXPIRE C 0
(integer) 1
mini-redis> TTL C
(integer) -2
mini-redis> SET 한 글
OK
mini-redis> INFO memory
used_memory:6
maxmemory:0
evicted_keys:1
```
