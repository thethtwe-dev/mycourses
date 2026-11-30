# Volumes & Networks

Containers are **disposable**: delete one and every file written inside it is gone. And by default, containers can't find each other by name. **Volumes** solve the first problem; **networks** solve the second.

## The problem with container storage

```bash
docker run -d --name db -e POSTGRES_PASSWORD=secret postgres:16
# ... create tables, insert data ...
docker rm -f db          # 💥 the data is gone with the container
```

Each container has a thin **writable layer** on top of the read-only image. It lives and dies with the container.

## Named volumes

A **volume** is storage managed by Docker that exists independently of any container:

```bash
docker volume create pgdata

docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16
```

`-v pgdata:/var/lib/postgresql/data` mounts the volume `pgdata` at the folder where Postgres stores its data. Now:

```bash
docker rm -f db                                   # delete the container
docker run -d --name db -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data postgres:16  # new container, same volume → data is still there ✅
```

```bash
docker volume ls
docker volume inspect pgdata
docker volume rm pgdata       # only when you really want to delete the data!
```

Use named volumes for **databases and any data your app must keep**.

## Bind mounts: share a folder from your computer

A **bind mount** maps a folder on the host into the container — perfect for **development**, where you want code changes to appear instantly without rebuilding:

```bash
docker run --rm -it -p 8000:8000 \
  -v "$(pwd)":/app -w /app \
  python:3.13-slim \
  python -m http.server 8000
```

Edit a file on your computer → the container sees the change immediately.

| | Named volume | Bind mount |
|---|---|---|
| Syntax | `-v name:/path` | `-v /host/path:/path` (absolute path, or `$(pwd)`) |
| Managed by | Docker | You |
| Best for | Database data, uploads in production | Source code during development, config files |

Add `:ro` to make a mount read-only: `-v ./nginx.conf:/etc/nginx/nginx.conf:ro`.

::: warning Back up volumes
A volume survives `docker rm`, but not a disk failure or `docker volume rm`. Back up databases with their own tools (`pg_dump`) — see [Deploying with Compose](../advanced/02-deploying-with-compose).
:::

## Networks: letting containers talk

Containers on the same **user-defined network** can reach each other **by name** — Docker runs a small DNS server for them:

```bash
docker network create shopnet

docker run -d --name db --network shopnet \
  -e POSTGRES_PASSWORD=secret postgres:16

docker run -d --name api --network shopnet -p 8000:8000 \
  -e DATABASE_URL=postgres://postgres:secret@db:5432/postgres \
  my-api:1.0
```

The API connects to the host name **`db`** — the container's name. Notice that the database has **no** `-p`: it's reachable from the `api` container through the network, but not from the internet. Only publish the ports that the outside world needs.

```
                        shopnet (private network)
  internet ──▶ :8000 ─┐  ┌───────────┐        ┌────────────┐
                      └─▶│    api    │──db───▶│     db     │  (no published port)
                         └───────────┘  :5432 └────────────┘
```

```bash
docker network ls
docker network inspect shopnet
docker run --rm --network shopnet alpine ping -c 2 db   # name resolution works
```

::: info The default bridge network
Containers started without `--network` join the default `bridge` network, where name lookup **doesn't** work. Always create your own network — or let Docker Compose do it for you (next level).
:::

### localhost inside a container

Inside a container, `localhost` is **the container itself**, not your computer. To reach a service on your computer from a container, use `host.docker.internal` (Docker Desktop; on Linux add `--add-host=host.docker.internal:host-gateway`).

## Running these by hand is tedious

Two containers, a network, a volume, environment variables, port mappings... typing these commands every time is error-prone. **Docker Compose** describes all of it in one file and starts everything with `docker compose up` — that's the [next level](../intermediate/02-docker-compose).

## Exercises

1. Create a volume, start Redis using it (`-v name:/data`) with `redis-server --appendonly yes`, set a key, delete the container, start a new one with the same volume, and check the key is still there.
2. Start PostgreSQL and a `postgres:16` client container on the same network, and connect from the client using the server's container name.
3. Why shouldn't you publish the database's port (`-p 5432:5432`) on a production server?

## Solutions

::: details Solution 1
```bash
docker volume create redisdata
docker run -d --name r1 -v redisdata:/data redis:7 redis-server --appendonly yes
docker exec r1 redis-cli set greeting mingalaba
docker rm -f r1

docker run -d --name r2 -v redisdata:/data redis:7 redis-server --appendonly yes
docker exec r2 redis-cli get greeting        # "mingalaba" ✅
docker rm -f r2
```
:::

::: details Solution 2
```bash
docker network create labnet
docker run -d --name pg --network labnet -e POSTGRES_PASSWORD=secret postgres:16
sleep 3   # give Postgres a moment to start
docker run --rm -it --network labnet -e PGPASSWORD=secret postgres:16 \
  psql -h pg -U postgres -c "select version();"
```
:::

::: details Solution 3
It exposes the database to the whole internet, where bots constantly scan for open database ports and try weak passwords. Only the app needs to reach the database, and it can do so over the private Docker network. If you need access yourself, use an SSH tunnel.
:::
