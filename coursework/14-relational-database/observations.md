# 8bit 게임 가이드 DB 검증

SQLite는 서버 프로세스 없이 평가자가 빈 DB에서 재실행할 수 있고 게임 가이드의 외래 키와 제약을 표현할 수 있다. 실행마다 외래 키 검사를 켠다. 아래 실행의 `RETURNING`은 변경 내용을 같은 문장에서 확인하는 데 썼으며 SQLite 3.35 이상이 필요하다.

중복 모델에서 한 세션 행의 게임 이름을 고치면 기존 이름과 새 이름이 공존한다. 정규화 뒤에는 게임 행을 한 번 고치면 기존 세션의 조인에도 새 이름이 표시된다. INNER JOIN은 실제 대화 10개를, LEFT JOIN은 대화가 없는 게임까지 포함해 13개 행을 반환했다.

- 기본 키는 게임 행의 식별자 중복을 막는다.
- 외래 키는 없는 계정의 대화 생성을 막는다.
- NOT NULL은 제목 없는 게임을 막는다.
- UNIQUE는 같은 카탈로그 slug로 두 게임이 등록되는 것을 막는다.

```text
$ python3 coursework/14-relational-database/verify.py
games: 10
users: 10
chat_sessions: 10
chat_messages: 12
query 01: [(11, 'Which platforms are valid?'), (9, 'What completes a level?'), (7, 'How do the tiles work?')]
query 02: [('beacon-drift', 'Beacon Drift'), ('gear-dock', 'Gear Dock'), ('moon-barge', 'Moon Barge')]
query 03: [('dotch-1', 1), ('dotch-1', 2), ('dotch-1', 3), ('circuit-keeper', 4), ('circuit-keeper', 5), ('cloud-route', 6), ('maze-signal', 7), ('pixel-orchard', 8), ('echo-cave', 9), ('beacon-drift', 10)]
query 04: [('demo-8', 10), ('demo-7', 9), ('demo-6', 8), ('demo-5', 7)]
query 05: [('dotch-1', 1), ('dotch-1', 2), ('dotch-1', 3), ('circuit-keeper', 4), ('circuit-keeper', 5), ('cloud-route', 6), ('maze-signal', 7), ('pixel-orchard', 8), ('echo-cave', 9), ('beacon-drift', 10), ('gear-dock', None), ('moon-barge', None), ('unplayed-demo', None)]
query 06: [(1, 3), (2, 2), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)]
query 07: [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1)]
query 08: [('demo-9',), ('demo-10',)]
query 09: [('dotch-1', 'Open Manual on the game detail page.')]
query 10: [('unplayed-demo',)]
기본 키: UNIQUE constraint failed: games.id
외래 키: FOREIGN KEY constraint failed
NOT NULL: NOT NULL constraint failed: games.title
UNIQUE: UNIQUE constraint failed: games.slug
중복 테이블: [('Dotch-1',), ('Dotch-1 Revised',)]
정규화 후: [('Dotch-1 Revised',)]
```
