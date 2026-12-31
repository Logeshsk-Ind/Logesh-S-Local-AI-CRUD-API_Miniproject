# Viva questions

1. What is the difference between `POST` and `PUT` in this API?
2. Where does Pydantic validation happen, and what does a 422 response mean?
3. Why is SQLite suitable for this local project, and what changes when several users write concurrently?
4. Why is an SQLAlchemy database session scoped to a request?
5. Why does the Ollama client use an async HTTP request?
6. Why does the API return 503 for a missing model but 504 for a timeout?
7. At what point is an AI history row committed, and how does that avoid recording failed answers?
8. How does the project make SQLite timestamps consistently UTC?
9. Why do the Uvicorn and systemd commands bind to `127.0.0.1`?
10. How does the test suite avoid depending on a running Llama model?
