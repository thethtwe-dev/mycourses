# Docker & Deployment

"It works on my machine" — but will it work on the server? **Docker** packages your application together with everything it needs (the right Python or Go version, libraries, settings) into an **image** that runs the same way everywhere: your laptop, a teammate's laptop, CI, and production.

In this course you'll go from your first container to a real deployment:

- Run, inspect and debug containers
- Write efficient, secure **Dockerfiles** for Python and Go apps
- Run an app with its database using **Docker Compose**
- Set up a Linux server, a domain and **HTTPS**
- Deploy automatically with **GitHub Actions**
- Ship the URL shortener from the API course to the internet

## Requirements

Comfortable with the terminal and Git ([Git course](/git/) beginner level). The project uses the app from the [HTTP & REST API Design](/api/) course.

::: tip The Dockerfiles in this course are tested
Whenever this site is updated, the project images in these lessons are actually built, started, and checked with an HTTP health check.
:::

## Course outline

### 🌱 Beginner

1. [What Are Containers?](./beginner/01-what-are-containers)
2. [Running Containers](./beginner/02-running-containers)
3. [Writing a Dockerfile](./beginner/03-writing-dockerfiles)
4. [Volumes & Networks](./beginner/04-volumes-and-networks)

### 🌿 Intermediate

1. [Multi-stage Builds](./intermediate/01-multi-stage-builds)
2. [Docker Compose](./intermediate/02-docker-compose)
3. [Configuration & Secrets](./intermediate/03-configuration-and-secrets)
4. [Image Best Practices](./intermediate/04-image-best-practices)

### 🌳 Advanced

1. [Servers, Domains & HTTPS](./advanced/01-servers-and-https)
2. [Deploying with Compose](./advanced/02-deploying-with-compose)
3. [CI/CD Pipelines](./advanced/03-ci-cd-pipeline)
4. [Project: Ship the URL Shortener](./advanced/04-project-ship-url-shortener)

👉 [Start the first lesson](./beginner/01-what-are-containers)
