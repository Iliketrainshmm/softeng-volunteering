-- create databases

CREATE TABLE users IF NOT EXISTS (
    id BIGSERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL, -- should always be hashed
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
)

CREATE TABLE projects IF NOT EXISTS (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
)

CREATE TABLE roles IF NOT EXISTS (
    id BIGSERIAL PRIMARY KEY,
    title TEXT UNIQUE NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
)

CREATE TABLE project_members IF NOT EXISTS (
    user_id BIGSERIAL NOT NULL REFERENCES users ON DELETE CASCADE,
    project_id BIGSERIAL NOT NULL REFERENCES projects ON DELETE CASCADE,
    role_id BIGSERIAL NOT NULL REFERENCES roles ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()

    PRIMARY KEY (user_id, role_id, project_id) -- users can have multiple roles
)

CREATE TABLE templates IF NOT EXISTS (
    id BIGSERIAL NOT NULL,
    user_id BIGSERIAL REFERENCES users ON DELETE SET NULL, --creator
    title UNIQUE TEXT NOT NULL,
    form JSONB NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
)

CREATE TABLE records IF NOT EXISTS (
    id BIGSERIAL NOT NULL,
    user_id BIGSERIAL REFERENCES users ON DELETE SET NULL, -- creator
    project_id BIGSERIAL REFERENCES projects ON DELETE CASCADE,
    record JSONB NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
)

-- seed default values

 INSERT INTO roles (title, description) VALUES ('ADMIN'), ('USER') ON CONFLICT DO NOTHING;