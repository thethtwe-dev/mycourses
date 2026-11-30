# What Are Containers?

## The problem

Your FastAPI app works on your laptop. On the server:

- Python is 3.9, but you used features from 3.12
- a library compiled against a different system library crashes
- an environment variable is missing
- your teammate on Windows can't run it at all

A **container** solves this by shipping the app **together with its environment**.

## Containers vs virtual machines

```
        Virtual machines                         Containers
 ┌──────────┐ ┌──────────┐            ┌──────────┐ ┌──────────┐ ┌──────────┐
 │  App A   │ │  App B   │            │  App A   │ │  App B   │ │  App C   │
 │  libs    │ │  libs    │            │  libs    │ │  libs    │ │  libs    │
 │ Guest OS │ │ Guest OS │            └──────────┘ └──────────┘ └──────────┘
 └──────────┘ └──────────┘            ┌──────────────────────────────────────┐
 ┌────────────────────────┐           │        Container runtime (Docker)    │
 │      Hypervisor        │           ├──────────────────────────────────────┤
 ├────────────────────────┤           │     Host operating system (Linux)    │
 │      Host OS           │           ├──────────────────────────────────────┤
 ├────────────────────────┤           │              Hardware                │
 │      Hardware          │           └──────────────────────────────────────┘
 └────────────────────────┘
```

| | Virtual machine | Container |
|---|---|---|
| Includes | A whole operating system | Just the app and its libraries |
| Size | Gigabytes | Megabytes |
| Start time | Minutes | Milliseconds to seconds |
| Isolation | Very strong (separate kernel) | Strong (shared kernel, isolated processes) |

A container is really just a normal **Linux process** with its own isolated view of the system — its own filesystem, network and process list — created with Linux kernel features (namespaces and cgroups). That's why containers are so light.

On macOS and Windows, Docker Desktop runs a small Linux VM behind the scenes, because containers need a Linux kernel.

## Key vocabulary

| Term | Meaning | Analogy |
|---|---|---|
| **Image** | A read-only template: filesystem + settings + the command to run | A class / a recipe |
| **Container** | A running (or stopped) instance of an image | An object / a cooked dish |
| **Dockerfile** | A text file with instructions to build an image | The recipe card |
| **Registry** | A server that stores images: Docker Hub, GitHub Container Registry (ghcr.io)... | An app store |
| **Tag** | A version label on an image: `python:3.13-slim`, `myapp:1.4.0` | A version number |

```
 Dockerfile ──docker build──▶ Image ──docker run──▶ Container(s)
                               │  ▲
                   docker push │  │ docker pull
                               ▼  │
                             Registry
```

One image can start many identical containers — that's how you scale an app to several copies.

## Installing Docker

- **macOS / Windows:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (free for personal use and small businesses). Alternatives on macOS: OrbStack, Colima.
- **Linux:** install Docker Engine: `curl -fsSL https://get.docker.com | sh`, then `sudo usermod -aG docker $USER` and log out and back in, so you don't need `sudo` for every command.

Check it works:

```bash
docker version
docker run hello-world
```

```text
Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

What just happened: Docker didn't find the `hello-world` image locally, **pulled** it from Docker Hub, created a container from it, ran it (it printed the message), and the container exited.

## Why developers love containers

- **Reproducible:** the same image runs identically everywhere.
- **Isolated:** two apps needing Python 3.11 and 3.13, or PostgreSQL 15 and 16, run side by side without conflicts.
- **Fast onboarding:** a new teammate runs `docker compose up` and has the app plus its database running in minutes.
- **Disposable:** try a database or tool, then delete it without leaving traces on your system.
- **The unit of deployment:** cloud platforms (AWS ECS, Google Cloud Run, Fly.io, Railway, Kubernetes) all run container images.

::: info Docker and Kubernetes
Docker builds and runs containers on one machine. **Kubernetes** orchestrates containers across many machines (scheduling, scaling, self-healing). You don't need Kubernetes for most projects — a single server with Docker Compose goes a long way, as you'll see in this course.
:::

## Exercises

1. In your own words: what is the difference between an image and a container?
2. Why does a container start so much faster than a virtual machine?
3. Install Docker and run `docker run hello-world`. Then run `docker images` and `docker ps -a`. What do you see?

## Solutions

::: details Solution 1
An **image** is a read-only package (files + settings + start command) — the blueprint. A **container** is a running instance created from an image, with its own writable layer and process. One image → many containers.
:::

::: details Solution 2
A VM boots a whole guest operating system. A container just starts a process on the already-running host kernel, in an isolated environment — there's no OS to boot.
:::

::: details Solution 3
```bash
docker run hello-world
docker images          # hello-world appears in the list of local images
docker ps -a           # a container from hello-world with status "Exited (0)"
```
`docker ps` shows only running containers; `-a` includes stopped ones. The container still exists after exiting until you remove it with `docker rm` (or start it with `--rm` so it's removed automatically).
:::
