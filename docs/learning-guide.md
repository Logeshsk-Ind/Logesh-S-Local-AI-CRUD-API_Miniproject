# Learning guide

## 1. Follow a CRUD request

FastAPI matches the URL and method to a route in `app/main.py`. A Pydantic request model checks the JSON before the handler runs. The handler uses a SQLAlchemy session to read or change SQLite rows, then FastAPI serializes the response.

**Checkpoint:** What response code should a successful create return, and why is create different from replace?

## 2. Understand database sessions

`get_db` provides a short-lived session to each request. The session is closed after the handler finishes, preventing one request's open connection from being reused indefinitely. Tests override this dependency to use a separate temporary database.

**Checkpoint:** Why should a test avoid pointing at the developer's normal SQLite file?

## 3. Understand timestamps

`utc_now()` creates timezone-aware UTC values. SQLite does not preserve timezone metadata in the same way as every database, so `UTCDateTime` restores UTC information when reading values back.

**Checkpoint:** Why is a timestamp with an explicit UTC offset safer than a machine-local timestamp?

## 4. Understand async AI calls

The AI route awaits the HTTPX network call instead of making a synchronous request in the event loop. Ollama is asked not to stream so the API can validate one completed answer before returning it.

**Checkpoint:** Why does the API use a timeout, and what status does it return when the timeout expires?

## 5. Understand persistence and failure handling

The AI history row is added only after Ollama returns a non-empty answer. This prevents a timeout or missing-model error from looking like a successful saved answer.

**Checkpoint:** Why should a failed AI call not create a normal history row?

## Try it

Start the app on loopback, use `/docs`, create a record, read it back, replace it, and delete it. Then ask one short question after checking the local model is available. See [demo.md](demo.md).
