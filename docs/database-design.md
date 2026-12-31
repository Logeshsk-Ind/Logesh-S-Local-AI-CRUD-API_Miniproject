# Database design

The default SQLAlchemy URL creates `local_ai_api.db` in the current working directory. Tables are created at application startup. The database file is excluded by `.gitignore`.

## `records`

| Column | Type | Constraints |
|---|---|---|
| `id` | integer | Primary key, indexed |
| `title` | string | Required, maximum 200 characters |
| `content` | text | Required, maximum 5,000 characters |
| `created_at` | UTC datetime | Required, set on insert |
| `updated_at` | UTC datetime | Required, set on insert and update |

## `ai_history`

| Column | Type | Constraints |
|---|---|---|
| `id` | integer | Primary key, indexed |
| `question` | text | Required |
| `answer` | text | Required |
| `model` | string | Required, maximum 100 characters |
| `created_at` | UTC datetime | Required |

The timestamp type converts values to UTC when writing and restores UTC timezone information when reading. No relationship is defined between AI history and records: prompts are not automatically attached to notes.
