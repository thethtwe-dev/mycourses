# Servers, Domains & HTTPS

To put an app on the internet you need three things: a **server** that's always on, a **domain name** pointing to it, and **HTTPS** so traffic is encrypted.

## Where to run your app

| Option | Examples | You manage | Good for |
|---|---|---|---|
| **VPS** (virtual private server) | DigitalOcean, Hetzner, Vultr, Linode, AWS Lightsail | The OS, Docker, updates | Learning, small–medium apps, full control, predictable cost (~$5–10/month) |
| **Container platforms** | Google Cloud Run, Fly.io, Railway, Render, AWS App Runner | Just the image | Getting started fast; scale to zero |
| **Kubernetes** | GKE, EKS, AKS, self-hosted | A cluster | Many services, large teams |

This course uses a **VPS with Docker Compose**: it's affordable, teaches you how everything fits together, and the same images run unchanged on any container platform later.

## Setting up a VPS

Create a server with **Ubuntu 24.04 LTS** (1 vCPU / 1–2 GB RAM is plenty to start), and add your **SSH public key** during creation (the same kind of key as in the [GitHub lesson](/git/beginner/05-github-and-remotes)).

```bash
ssh root@203.0.113.10              # your server's IP address
```

### First steps on a new server

```bash
# 1. updates
apt update && apt upgrade -y

# 2. a normal user with sudo rights, using your SSH key
adduser deploy
usermod -aG sudo deploy
rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy

# 3. firewall: allow only SSH and web traffic
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable

# 4. Docker
curl -fsSL https://get.docker.com | sh
usermod -aG docker deploy
```

Then log in as `deploy` and harden SSH in `/etc/ssh/sshd_config`:

```text
PermitRootLogin no
PasswordAuthentication no
```

```bash
sudo systemctl restart ssh
```

::: danger Test before you lock yourself out
Keep your current SSH session open, and confirm you can log in as `deploy` with your key **in a second terminal** before disabling root login and passwords.
:::

Turn on automatic security updates: `sudo apt install unattended-upgrades`.

::: warning Docker and ufw
Ports you publish with Docker (`-p 5432:5432`) **bypass ufw's rules**. Never publish database ports on a server; let only the reverse proxy publish 80 and 443, and keep everything else on Docker's private network.
:::

## Domain names and DNS

Buy a domain from a registrar (Cloudflare, Namecheap, Porkbun...). Then create **DNS records** pointing to your server:

| Type | Name | Value | Meaning |
|---|---|---|---|
| `A` | `@` | `203.0.113.10` | `example.com` → this IPv4 address |
| `A` | `api` | `203.0.113.10` | `api.example.com` → same server |
| `AAAA` | `@` | `2001:db8::10` | IPv6 address (if your server has one) |
| `CNAME` | `www` | `example.com` | `www.example.com` is an alias |

DNS changes can take minutes to hours to spread. Check with `dig api.example.com +short` or `nslookup api.example.com`.

## Reverse proxy

You don't expose your app containers directly. A **reverse proxy** receives all traffic on ports 80/443, handles **HTTPS**, and forwards requests to the right container:

```
                         ┌───────────── server ──────────────┐
 https://example.com ───▶│ :443  reverse proxy ──▶ app:8080  │
 https://api.example.com▶│       (Caddy)       ──▶ api:8000  │
                         │                            │      │
                         │                       db:5432     │  (private)
                         └───────────────────────────────────┘
```

It also lets you run several apps on one server, add compression, security headers and rate limits in one place, and update apps without the domain going down.

## HTTPS with Caddy

**Caddy** is a web server that gets and renews free HTTPS certificates from Let's Encrypt **automatically**. A complete configuration (`Caddyfile`):

```text
example.com {
    reverse_proxy app:8080
}

api.example.com {
    reverse_proxy api:8000
    encode gzip
    header Strict-Transport-Security "max-age=31536000; includeSubDomains"
}
```

That's it — no certificate commands. Caddy obtains certificates for both domains on first start (the DNS must already point to the server and ports 80/443 must be open), renews them before they expire, and redirects HTTP to HTTPS.

::: info Nginx + Certbot
The other classic setup is **Nginx** as the reverse proxy and **Certbot** for Let's Encrypt certificates. It's more configuration, but you'll meet it everywhere. **Traefik** is another popular choice that reads routing rules from Docker labels.
:::

## Running Caddy with Compose

<!-- check: compose -->
```yaml
# compose.yaml on the server
services:
  caddy:
    image: caddy:2
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
      - "443:443/udp"                 # HTTP/3
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data              # certificates — keep them, or you'll hit Let's Encrypt rate limits
      - caddy_config:/config

  app:
    image: ghcr.io/thethtwe-dev/hello-api:1.0
    restart: unless-stopped
    # no "ports:" — only Caddy can reach it, through the compose network

volumes:
  caddy_data:
  caddy_config:
```

## Exercises

1. You want `shop.example.com` to point to your server at `198.51.100.7`. Which DNS record do you create?
2. Write a Caddyfile that serves `blog.example.com` from a container named `blog` on port 3000 and redirects `www.blog.example.com` to it.
3. Why should the app container **not** have a `ports:` section on the server?
4. List four things you do on a brand-new VPS before deploying anything.

## Solutions

::: details Solution 1
An `A` record with name `shop` and value `198.51.100.7` (in the `example.com` zone).
:::

::: details Solution 2
```text
blog.example.com {
    reverse_proxy blog:3000
}

www.blog.example.com {
    redir https://blog.example.com{uri} permanent
}
```
:::

::: details Solution 3
Only the reverse proxy should be reachable from the internet. Publishing the app's port would bypass HTTPS, security headers and rate limits — and Docker's published ports even bypass the `ufw` firewall. The proxy reaches the app over the private compose network.
:::

::: details Solution 4
1. Install updates (`apt update && apt upgrade`) and enable unattended security upgrades.
2. Create a non-root user with sudo, log in with SSH keys only, and disable root login and password authentication.
3. Turn on a firewall allowing only SSH, 80 and 443.
4. Install Docker (and add your user to the `docker` group).

Also worth doing: set the timezone, set up backups, and enable your provider's monitoring.
:::
