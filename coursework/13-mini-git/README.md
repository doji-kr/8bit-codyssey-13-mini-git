# 13 · 8bit 릴리스 이력

Python 3.10 이상에서 `python3 coursework/13-mini-git/main.py`로 실행한다. 게임 매뉴얼과 패키지 릴리스에 대한 커밋 메타데이터를 다룬다.

```text
INIT "8bit Release Team"
COMMIT "Publish Dotch-1"
BRANCH manual-refresh
SWITCH manual-refresh
COMMIT "Clarify keyboard controls"
SWITCH main
COMMIT "Publish storefront update"
LOG
LOG --sort-by=date
LOG --sort-by=author
SEARCH controls
SEARCH --author="8bit Release Team"
ANCESTORS 00000002
PATH 00000002 00000003
QUIT
```

커밋 삽입 순서는 부모가 자식보다 앞선다. 키워드와 작성자는 각각 역색인으로 조회한다. 날짜·작성자 정렬은 직접 구현한 병합 정렬을 사용한다. 최단 경로는 부모 연결을 무방향으로 탐색하고 후보를 커밋 해시 순으로 방문한다.
