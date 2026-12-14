# TaskFlow - DevOps Assignment 3

TaskFlow is a small Flask task manager (create, list, toggle and delete tasks) backed by a
**MySQL 8.0 database server**. Both run as containers with Docker Compose:

| Service | Container | Purpose |
|---|---|---|
| `db` | `taskflow-db` | MySQL 8.0, data in volume `taskflow-mysql-data` |
| `app` | `taskflow-app` | Flask + Gunicorn, published on port **8081** |

## Run

```bash
docker compose up --build -d --wait
```

Open `http://localhost:8081` (health check: `/health`). Stop with `docker compose down`.

## CI/CD (Jenkinsfile)

A push to `main` triggers Jenkins through a GitHub webhook. The pipeline:

1. checks out this repository and reads the commit author's email (`git log -1 --format=%ae`);
2. builds and starts the app + MySQL with Docker Compose (Build stage);
3. clones the Selenium test repository
   (https://github.com/SufwanAmir/devops-assignment3-tests);
4. runs the 16 headless-Chrome Selenium tests inside a Docker container;
5. publishes the JUnit report and emails the results to the commit author.
