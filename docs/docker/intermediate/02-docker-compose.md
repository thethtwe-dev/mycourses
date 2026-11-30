# Docker Compose

Real apps have several parts: the API, a database, maybe a cache and a background worker. **Docker Compose** describes them all in one `compose.yaml` file and runs them together.

## A first compose file

An API with PostgreSQL:

<!-- check: compose -->
```yaml
# compose.yaml
services:
  api:
    build: .                                  # build the image from ./Dockerfile
    ports:
      - "8080:8080"
    environment:
      DATABASE_URL: postgres://shop:secret@db:5432/shop
    depends_on:
      db:
        condition: service_healthy            # wait until the database is ready

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql/data      # keep data between restarts
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  pgdata:
```

What Compose does for you automatically:

- Creates a private **network**; services reach each other by **service name** (`db`).
- Creates the named **volume** `pgdata`.
- Builds the `api` image and starts the containers in the right order.

## Everyday commands

```bash
docker compose up -d            # build (if needed) and start everything in the background
docker compose ps               # status of each service
docker compose logs -f api      # follow one service's logs
docker compose exec db psql -U shop     # run a command inside a running service
docker compose up -d --build    # rebuild images after code changes
docker compose restart api
docker compose stop             # stop, keep containers
docker compose down             # stop and remove containers + network (volumes are kept)
docker compose down -v          # ...and delete volumes too ⚠️ (database data!)
```

## A development setup

During development you want code changes to apply **without rebuilding**. Mount your source code and run the dev server with auto-reload:

<!-- check: compose -->
```yaml
# compose.yaml
services:
  api:
    build: .
    command: fastapi dev app.py --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    volumes:
      - ./:/app                     # your code, live inside the container
    environment:
      DATABASE_URL: postgres://shop:secret@db:5432/shop
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: shop
    ports:
      - "127.0.0.1:5432:5432"       # reachable from your laptop's tools, not the network
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro   # runs on first start
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
      interval: 5s
      retries: 10

  redis:
    image: redis:7-alpine

  adminer:                          # a web UI for the database: http://localhost:8081
    image: adminer
    ports:
      - "8081:8080"

volumes:
  pgdata:
```

A new teammate clones the repository, runs `docker compose up`, and has the whole stack — API, PostgreSQL with sample data, Redis and a database UI — running in minutes, without installing any of it.

::: tip Initial SQL
The official Postgres image runs every `.sql` file in `/docker-entrypoint-initdb.d/` the **first** time the volume is created. Mount the [shop.sql](/sql/shop.sql) sample database there to start with data.
:::

## Key compose options

| Option | Purpose |
|---|---|
| `image:` / `build:` | Use an existing image, or build one from a Dockerfile |
| `ports:` | Publish ports `"host:container"` |
| `environment:` / `env_file:` | Environment variables (inline or from a file) |
| `volumes:` | Named volumes or bind mounts |
| `depends_on:` | Start order (with `condition: service_healthy` to wait for health checks) |
| `restart:` | `unless-stopped` / `always` — restart after crashes and reboots |
| `command:` | Override the image's default command |
| `healthcheck:` | How to know the service is ready |
| `profiles:` | Optional services, started only with `--profile` |

## Several compose files

Keep a base file and override parts per environment:

```bash
docker compose -f compose.yaml -f compose.prod.yaml up -d
```

Values in later files override earlier ones. A common pattern: `compose.yaml` for development (bind mounts, debug tools), and a production file without them.

## Scaling a service

```bash
docker compose up -d --scale worker=3
```

Runs three copies of a `worker` service (for example, background job processors). Services with a fixed published port can't be scaled this way — put a load balancer in front instead.

## Exercises

1. Write a `compose.yaml` that runs Redis and the `hello-api` image from [Writing a Dockerfile](../beginner/03-writing-dockerfiles), with the API on host port 8080.
2. Add a health check to the API service that calls `/health` using Python, and make a second service wait until it is healthy.
3. What's the difference between `docker compose down` and `docker compose down -v`? When could the second one hurt you?

## Solutions

::: details Solution 1
<!-- check: compose -->
```yaml
services:
  api:
    build: .
    image: hello-api:1.0
    ports:
      - "8080:8080"
    environment:
      GREETING: Hello from Compose
  cache:
    image: redis:7-alpine
```
:::

::: details Solution 2
<!-- check: compose -->
```yaml
services:
  api:
    build: .
    ports:
      - "8080:8080"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health', timeout=2)"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 5s

  smoke-test:
    image: curlimages/curl:8.10.1
    command: ["curl", "-fsS", "http://api:8080/"]
    depends_on:
      api:
        condition: service_healthy
```
`smoke-test` starts only once `api` reports healthy, and reaches it by its service name `api`.
:::

::: details Solution 3
`down` removes containers and the network but **keeps named volumes**, so your database data survives. `down -v` also deletes the volumes — great for a clean reset in development, disastrous if you run it on a server with real data.
:::
