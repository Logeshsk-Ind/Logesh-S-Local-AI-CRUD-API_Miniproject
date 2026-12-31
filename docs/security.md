# Security notes

## Current safeguards

- Documented server commands bind to `127.0.0.1`, not all network interfaces.
- No login system or API authentication is implemented; this is a local learning project, not a multi-user service.
- Request text is length-limited and validated; SQLAlchemy uses parameterized statements.
- Ollama calls target the configured local service and use a finite timeout.
- Failed generations are not persisted.
- `.env`, SQLite files, and Python virtual environments are ignored by Git.

## Operator responsibilities

- Do not bind the unauthenticated API to a public or shared network.
- Keep secrets out of `.env.example`; do not commit `.env`.
- Restrict filesystem access to the project and database.
- Review prompts and outputs before using them in sensitive contexts. No prompt-injection filter or content moderation is claimed.
- Treat local Ollama output as untrusted text; it is returned as JSON and is not executed.

## Out of scope

Authentication, authorization, encryption at rest, audit controls, public hosting, and threat-model certification are not implemented.
