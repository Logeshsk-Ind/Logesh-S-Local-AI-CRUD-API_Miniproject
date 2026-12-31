# Project roadmap

This roadmap tracks only the supplied project specification.

| Phase | Deliverable | State |
|---|---|---|
| 1 | Project files, settings, and SQLite schema | Implemented |
| 2 | CRUD routes and tests | Implemented |
| 3 | Ollama `/ai/ask` and mocked tests | Implemented |
| 4 | systemd unit and documentation | Installed and enabled in Ubuntu WSL; status, journal, permissions, and systemd security analysis verified |
| 5 | Run app and exercise endpoints | Verified on service: CRUD/docs routes, live Ollama request, automatic restart after SIGKILL, and SQLite persistence across restart |

No additional API features are included in this roadmap.
