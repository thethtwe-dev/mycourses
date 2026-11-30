# Running Containers

## Your first real containers

```bash
docker run --rm python:3.13-slim python -c "print('Hello from a container!')"
```

`docker run IMAGE COMMAND` creates a container from the image and runs the command. `--rm` deletes the container when it exits.

An interactive shell inside a container:

```bash
docker run --rm -it python:3.13-slim bash
root@3f9c2a1b:/# python --version
Python 3.13.x
root@3f9c2a1b:/# exit
```

`-i` keeps input open and `-t` gives you a terminal. Anything you change inside disappears when the container is removed.

## Long-running services

```bash
docker run -d --name web -p 8080:80 nginx:1.27
```

| Flag | Meaning |
|---|---|
| `-d` | **Detached**: run in the background |
| `--name web` | A name, so you don't need the random ID |
| `-p 8080:80` | Publish a port: **host port 8080 → container port 80** |

Open `http://localhost:8080` — that's Nginx running inside the container.

```
 your browser ──▶ localhost:8080 ──(port mapping)──▶ container port 80 ──▶ nginx
```

::: tip Ports: host first, container second
`-p HOST:CONTAINER`. A container listens on its own ports; nothing is reachable from outside unless you publish it.
:::

## Managing containers

```bash
docker ps                    # running containers
docker ps -a                 # all, including stopped
docker logs web              # what the container printed
docker logs -f web           # follow the logs live (Ctrl+C to stop following)
docker exec -it web sh       # open a shell INSIDE the running container
docker stop web              # stop (sends SIGTERM, then SIGKILL after 10 s)
docker start web             # start it again
docker restart web
docker rm web                # delete a stopped container (-f to force a running one)
docker stats                 # live CPU / memory usage
docker inspect web           # all details as JSON (IP address, mounts, env...)
```

## Environment variables

Configuration goes in through environment variables:

```bash
docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=shop \
  -p 5432:5432 \
  postgres:16
```

Now you have a real PostgreSQL server — no installation, and `docker rm -f db` removes it completely. Connect from the container itself:

```bash
docker exec -it db psql -U postgres -d shop
```

(This is how the [PostgreSQL lesson](/sql/advanced/03-postgresql) suggests running Postgres.)

## Images

```bash
docker pull redis:7          # download an image
docker images                # list local images
docker rmi redis:7           # delete an image
docker image prune           # delete unused ("dangling") images
docker system df             # how much disk Docker uses
docker system prune          # clean up stopped containers, unused networks, dangling images
```

### Image names and tags

```
ghcr.io/thethtwe-dev/shortener:1.2.0
└──┬──┘ └─────┬─────┘ └───┬───┘ └─┬─┘
registry   namespace     name     tag
```

- No registry → Docker Hub. No namespace → official images (`library/python`).
- No tag → `latest`. **`latest` doesn't mean "newest"** — it's just the default tag name. Pin versions for anything important: `python:3.13-slim`, `postgres:16.4`.
- Variants: `-slim` (smaller Debian), `-alpine` (tiny, uses musl libc — sometimes causes problems with Python packages).

## The container lifecycle

```
           docker create          docker start
 image ─────────────────▶ created ──────────────▶ running ──┐
                                        ▲                    │ exits / docker stop
                                        │ docker start       ▼
                                        └────────────── stopped (exited) ──▶ docker rm ──▶ gone
```

`docker run` = `create` + `start` in one step.

Restart policies keep services running after crashes or reboots:

```bash
docker run -d --restart unless-stopped --name web nginx:1.27
```

## Debugging checklist

When a container doesn't work:

1. `docker ps -a` — is it running, or did it exit? Look at the exit code.
2. `docker logs <name>` — the error is almost always here.
3. `docker exec -it <name> sh` — look around inside: are files where you expect? Is the config right?
4. `docker inspect <name>` — check ports, environment variables and mounts.
5. Is the app listening on `0.0.0.0`? An app that listens only on `127.0.0.1` **inside** a container can't be reached through a published port.

## Exercises

1. Run Redis in the background with the name `cache`, publish port 6379, then use `docker exec` to run `redis-cli ping` inside it.
2. Start a container from `python:3.13-slim` that prints the Python version and is removed automatically.
3. Run `nginx:1.27` on host port 9000, check it with `curl`, look at its logs, then stop and remove it.
4. A container exits immediately after `docker run -d`. Which two commands do you run first?

## Solutions

::: details Solution 1
```bash
docker run -d --name cache -p 6379:6379 redis:7
docker exec cache redis-cli ping          # PONG
```
:::

::: details Solution 2
```bash
docker run --rm python:3.13-slim python --version
```
:::

::: details Solution 3
```bash
docker run -d --name web9000 -p 9000:80 nginx:1.27
curl -I http://localhost:9000             # HTTP/1.1 200 OK, Server: nginx/...
docker logs web9000                       # shows the request you just made
docker rm -f web9000                      # stop and remove in one step
```
:::

::: details Solution 4
`docker ps -a` (see the exit code) and `docker logs <name>` (see the error message). The most common causes: the app crashed on startup (missing environment variable, wrong command), or the command finished — containers stop when their main process ends.
:::
