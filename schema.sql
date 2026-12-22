CREATE TABLE IF NOT EXISTS users (
    id       SERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    district TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS books (
    id           SERIAL PRIMARY KEY,
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title        TEXT NOT NULL,
    author       TEXT NOT NULL,
    is_available BOOLEAN NOT NULL DEFAULT TRUE
);
