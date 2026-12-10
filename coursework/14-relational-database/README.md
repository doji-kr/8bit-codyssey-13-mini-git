# 14 · 8bit 게임 가이드 DB

Storefront game records remain in the catalog database. This module defines the game guide database and links conversations to a game by its unique catalog slug.

```mermaid
erDiagram
    GAMES ||--o{ CHAT_SESSIONS : grounds
    USERS ||--o{ CHAT_SESSIONS : owns
    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : contains
    GAMES {
        integer id PK
        text slug UK
        text title
        text guide_text
    }
    USERS {
        integer id PK
        text username UK
        text password_hash
    }
    CHAT_SESSIONS {
        integer id PK
        integer user_id FK
        integer game_id FK
        text created_at
    }
    CHAT_MESSAGES {
        integer id PK
        integer session_id FK
        text role
        text body
        text created_at
    }
```

Run the verifier with Python 3.10 or later. It loads the schema and fixtures into an in-memory SQLite database, runs the ten queries, checks the expected rows and tests the four constraints and the normalization comparison.

```sh
python3 coursework/14-relational-database/verify.py
```

[실행 출력·관찰](observations.md) · [스키마](schema.sql) · [샘플 데이터](sample_data.sql) · [업무 질의](queries.sql)
