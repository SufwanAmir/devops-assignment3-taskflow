# TaskFlow - DevOps Assignment 3

A database-backed Flask task manager. It uses SQLite for persistence and is deployed as a Docker container.

## Local run

```bash
docker compose up --build
```

Open `http://localhost:8081`. Stop it with `docker compose down`.

## CI/CD

The Jenkinsfile deploys the app with Docker Compose, clones the separate Selenium test repository, runs the tests in a Chrome container, then emails the address of the most recent commit author.
