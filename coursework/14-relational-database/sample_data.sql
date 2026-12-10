PRAGMA foreign_keys = ON;
BEGIN;

INSERT INTO games (id, slug, title, guide_text) VALUES
    (1, 'dotch-1', 'Dotch-1', 'Sample guide for the Dotch-1 terminal.'),
    (2, 'circuit-keeper', 'Circuit Keeper', 'Rotate tiles to complete the circuit.'),
    (3, 'cloud-route', 'Cloud Route', 'Land on the marked platforms to progress.'),
    (4, 'maze-signal', 'Maze Signal', 'Follow the beacons through the maze.'),
    (5, 'pixel-orchard', 'Pixel Orchard', 'Collect ripe fruit in each round.'),
    (6, 'echo-cave', 'Echo Cave', 'Listen for the chime before moving.'),
    (7, 'beacon-drift', 'Beacon Drift', 'Follow the lit buoys through the channel.'),
    (8, 'gear-dock', 'Gear Dock', 'Match gears to their colored slots.'),
    (9, 'moon-barge', 'Moon Barge', 'Balance cargo between the two decks.'),
    (10, 'unplayed-demo', 'Unplayed Demo', 'No player has opened this guide.');

WITH RECURSIVE numbers(n) AS (
    SELECT 1 UNION ALL SELECT n + 1 FROM numbers WHERE n < 10
)
INSERT INTO users (id, username, password_hash)
SELECT n, 'demo-' || n, '!sample-login-disabled' FROM numbers;

INSERT INTO chat_sessions (id, user_id, game_id, created_at) VALUES
    (1, 1, 1, '2026-12-10 09:00:00'), (2, 1, 1, '2026-12-10 09:05:00'),
    (3, 2, 1, '2026-12-10 10:00:00'), (4, 2, 2, '2026-12-10 10:10:00'),
    (5, 3, 2, '2026-12-10 10:20:00'), (6, 4, 3, '2026-12-10 11:00:00'),
    (7, 5, 4, '2026-12-10 11:10:00'), (8, 6, 5, '2026-12-10 11:20:00'),
    (9, 7, 6, '2026-12-10 11:30:00'), (10, 8, 7, '2026-12-10 11:40:00');

INSERT INTO chat_messages (session_id, role, body) VALUES
    (1, 'user', 'Where is the guide?'), (1, 'assistant', 'Open the manual from the game detail.'),
    (2, 'user', 'Can I open it again?'), (2, 'assistant', 'Use your guide history.'),
    (3, 'user', 'Where do I start?'), (3, 'assistant', 'Start at the terminal menu.'),
    (4, 'user', 'How do the tiles work?'), (4, 'assistant', 'Rotate tiles to connect the endpoints.'),
    (5, 'user', 'What completes a level?'), (5, 'assistant', 'Complete a circuit.'),
    (6, 'user', 'Which platforms are valid?'), (6, 'assistant', 'Use the marked ones.');

COMMIT;
