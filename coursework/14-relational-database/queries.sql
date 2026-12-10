-- 사용자는 8bit 편집자와 가이드 운영자다. 최근 질문과 이용량을 보고 매뉴얼을 개선한다.
-- 01 일반 조회: 검토할 최근 질문 세 개는 무엇인가?
SELECT id, body FROM chat_messages WHERE role = 'user' ORDER BY id DESC LIMIT 3;

-- 02 일반 조회: 이번 배포에서 매뉴얼 점검 대상이 되는 카탈로그 뒤쪽 게임은?
SELECT slug, title FROM games WHERE id >= 7 ORDER BY id LIMIT 3;

-- 03 INNER JOIN: 실제로 대화를 시작한 게임과 대화 번호는?
SELECT g.slug, s.id AS session FROM games AS g
INNER JOIN chat_sessions AS s ON s.game_id = g.id ORDER BY g.id, s.id;

-- 04 INNER JOIN: 계정별 최근 대화의 소유자는?
SELECT u.username, s.id AS session FROM users AS u
INNER JOIN chat_sessions AS s ON s.user_id = u.id ORDER BY s.id DESC LIMIT 4;

-- 05 LEFT JOIN: 이용 기록이 없는 게임까지 포함한 전체 가이드 배치는?
SELECT g.slug, s.id AS session FROM games AS g
LEFT JOIN chat_sessions AS s ON s.game_id = g.id ORDER BY g.id, s.id;

-- 06 집계: 게임별 가이드 세션은 몇 개인가?
SELECT game_id, COUNT(*) AS conversations FROM chat_sessions
GROUP BY game_id ORDER BY conversations DESC, game_id;

-- 07 집계: 세션별로 들어온 사용자 질문은 몇 개인가?
SELECT session_id, COUNT(*) AS questions FROM chat_messages WHERE role = 'user'
GROUP BY session_id ORDER BY session_id;

-- 08 서브쿼리: 아직 가이드를 이용하지 않은 계정은?
SELECT username FROM users
WHERE NOT EXISTS (SELECT 1 FROM chat_sessions WHERE user_id = users.id)
ORDER BY id;

-- 09 수정: 매뉴얼 초판의 안내 문장을 편집한 결과는?
UPDATE games SET guide_text = 'Open Manual on the game detail page.' WHERE slug = 'dotch-1'
RETURNING slug, guide_text;

-- 10 삭제: 테스트용 미사용 카탈로그 항목을 정리할 수 있는가?
DELETE FROM games WHERE slug = 'unplayed-demo' RETURNING slug;
