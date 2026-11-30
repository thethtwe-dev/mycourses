# Server၊ Domain နဲ့ HTTPS

App တစ်ခုကို internet ပေါ် တင်ဖို့ အရာ သုံးခု လိုပါတယ်: အမြဲ ဖွင့်ထားတဲ့ **server** တစ်ခု၊ အဲဒါကို ညွှန်တဲ့ **domain name** တစ်ခုနဲ့ traffic ကို encrypt လုပ်ဖို့ **HTTPS**။

## App ကို ဘယ်မှာ run မလဲ

| ရွေးချယ်မှု | ဥပမာ | ကိုယ်စီမံရမှာ | သင့်တော်တာ |
|---|---|---|---|
| **VPS** (virtual private server) | DigitalOcean, Hetzner, Vultr, Linode, AWS Lightsail | OS၊ Docker၊ update များ | သင်ယူခြင်း၊ app အသေး–အလတ်၊ ထိန်းချုပ်မှု အပြည့်၊ ကြိုခန့်မှန်းနိုင်တဲ့ ကုန်ကျစရိတ် (~$5–10/လ) |
| **Container platform များ** | Google Cloud Run, Fly.io, Railway, Render, AWS App Runner | Image တစ်ခုတည်း | အမြန် စတင်ခြင်း၊ သုညအထိ scale |
| **Kubernetes** | GKE, EKS, AKS, ကိုယ်တိုင် host | Cluster တစ်ခု | Service အများကြီး၊ အဖွဲ့ကြီးများ |

ဒီ course က **Docker Compose ပါတဲ့ VPS** ကို သုံးပါတယ်: ဈေးသက်သာ၊ အားလုံး ဘယ်လို ဆက်စပ်လဲ သင်ပေးပြီး image တူတွေက နောက်ပိုင်း ဘယ် container platform ပေါ်မှာမဆို မပြောင်းဘဲ run ပါတယ်။

## VPS တစ်ခု setup လုပ်ခြင်း

**Ubuntu 24.04 LTS** နဲ့ server တစ်ခု ဆောက်ပါ (စဖို့ 1 vCPU / 1–2 GB RAM လုံလောက်ပါတယ်)၊ ဆောက်တုန်း ကိုယ့် **SSH public key** ကို ထည့်ပါ ([GitHub သင်ခန်းစာ](/my/git/beginner/05-github-and-remotes) ထဲက key အမျိုးအစား တူတူပါ)။

```bash
ssh root@203.0.113.10              # your server's IP address
```

### Server အသစ်ပေါ်မှာ ပထမဆုံး အဆင့်များ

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

ပြီးရင် `deploy` အနေနဲ့ login ဝင်ပြီး `/etc/ssh/sshd_config` ထဲမှာ SSH ကို ခိုင်မာအောင် လုပ်ပါ:

```text
PermitRootLogin no
PasswordAuthentication no
```

```bash
sudo systemctl restart ssh
```

::: danger ကိုယ့်ကိုယ်ကို အပြင်မှာ မပိတ်မိခင် စမ်းပါ
လက်ရှိ SSH session ကို ဖွင့်ထားပြီး root login နဲ့ password တွေကို မပိတ်ခင် **ဒုတိယ terminal မှာ** key နဲ့ `deploy` အနေနဲ့ login ဝင်လို့ရကြောင်း အတည်ပြုပါ။
:::

အလိုအလျောက် security update တွေကို ဖွင့်ပါ: `sudo apt install unattended-upgrades`။

::: warning Docker နဲ့ ufw
Docker နဲ့ publish လုပ်တဲ့ port တွေ (`-p 5432:5432`) က **ufw ရဲ့ စည်းမျဉ်းတွေကို ကျော်သွားပါတယ်**။ Server ပေါ်မှာ database port တွေကို ဘယ်တော့မှ publish မလုပ်ပါနဲ့၊ reverse proxy ကိုပဲ 80 နဲ့ 443 ကို publish ခွင့်ပေးပြီး ကျန်တာ အားလုံးကို Docker ရဲ့ private network ပေါ်မှာ ထားပါ။
:::

## Domain name နဲ့ DNS

Registrar (Cloudflare, Namecheap, Porkbun...) တစ်ခုကနေ domain တစ်ခု ဝယ်ပါ။ ပြီးရင် ကိုယ့် server ကို ညွှန်တဲ့ **DNS record** တွေ ဆောက်ပါ:

| Type | Name | Value | အဓိပ္ပာယ် |
|---|---|---|---|
| `A` | `@` | `203.0.113.10` | `example.com` → ဒီ IPv4 address |
| `A` | `api` | `203.0.113.10` | `api.example.com` → server တူတူ |
| `AAAA` | `@` | `2001:db8::10` | IPv6 address (server မှာ ရှိရင်) |
| `CNAME` | `www` | `example.com` | `www.example.com` က alias ပါ |

DNS ပြောင်းလဲမှုတွေ ပျံ့နှံ့ဖို့ မိနစ်ကနေ နာရီအထိ ကြာနိုင်ပါတယ်။ `dig api.example.com +short` ဒါမှမဟုတ် `nslookup api.example.com` နဲ့ စစ်ပါ။

## Reverse proxy

App container တွေကို တိုက်ရိုက် မထုတ်ပြပါဘူး။ **Reverse proxy** က port 80/443 ပေါ်က traffic အားလုံးကို လက်ခံပြီး **HTTPS** ကို ကိုင်တွယ်ကာ request တွေကို မှန်ကန်တဲ့ container ဆီ ဆက်ပို့ပါတယ်:

```
                         ┌───────────── server ──────────────┐
 https://example.com ───▶│ :443  reverse proxy ──▶ app:8080  │
 https://api.example.com▶│       (Caddy)       ──▶ api:8000  │
                         │                            │      │
                         │                       db:5432     │  (private)
                         └───────────────────────────────────┘
```

Server တစ်လုံးပေါ်မှာ app အများကြီး run ခွင့်ပေးပြီး compression၊ security header နဲ့ rate limit တွေကို နေရာတစ်ခုတည်းမှာ ထည့်နိုင်ကာ domain မကျဘဲ app တွေကို update လုပ်နိုင်ပါတယ်။

## Caddy နဲ့ HTTPS

**Caddy** က Let's Encrypt ကနေ အခမဲ့ HTTPS certificate တွေကို **အလိုအလျောက်** ယူပြီး သက်တမ်းတိုးပေးတဲ့ web server ပါ။ Configuration အပြည့်အစုံ (`Caddyfile`):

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

ဒါပါပဲ — certificate command မလိုပါဘူး။ Caddy က ပထမဆုံး စတဲ့အခါ domain နှစ်ခုလုံးအတွက် certificate တွေ ယူပါတယ် (DNS က server ကို ညွှန်ပြီးသား ဖြစ်ရမယ်၊ port 80/443 ပွင့်နေရမယ်)၊ သက်တမ်းမကုန်ခင် သက်တမ်းတိုးပြီး HTTP ကို HTTPS ဆီ redirect လုပ်ပါတယ်။

::: info Nginx + Certbot
နောက်ထပ် ဂန္ထဝင် setup က reverse proxy အဖြစ် **Nginx** နဲ့ Let's Encrypt certificate အတွက် **Certbot** ပါ။ Configuration ပိုများပေမဲ့ နေရာတိုင်းမှာ တွေ့ရပါလိမ့်မယ်။ **Traefik** က Docker label တွေကနေ routing စည်းမျဉ်းတွေကို ဖတ်တဲ့ နောက်ထပ် လူကြိုက်များတဲ့ ရွေးချယ်မှုပါ။
:::

## Compose နဲ့ Caddy run ခြင်း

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

## လေ့ကျင့်ခန်းများ

1. `shop.example.com` ကို `198.51.100.7` မှာရှိတဲ့ ကိုယ့် server ဆီ ညွှန်စေချင်ပါတယ်။ ဘယ် DNS record ကို ဆောက်မလဲ?
2. `blog.example.com` ကို port 3000 ပေါ်က `blog` container ကနေ serve လုပ်ပြီး `www.blog.example.com` ကို အဲဒီဆီ redirect လုပ်တဲ့ Caddyfile ရေးပါ။
3. Server ပေါ်မှာ app container မှာ `ports:` အပိုင်း ဘာကြောင့် **မရှိသင့်** လဲ?
4. ဘာမှ deploy မလုပ်ခင် VPS အသစ်စက်စက် ပေါ်မှာ လုပ်ရမယ့် အရာ လေးခုကို စာရင်းပြုစုပါ။

## အဖြေများ

::: details အဖြေ ၁
နာမည် `shop` နဲ့ value `198.51.100.7` ပါတဲ့ `A` record (`example.com` zone ထဲမှာ)။
:::

::: details အဖြေ ၂
```text
blog.example.com {
    reverse_proxy blog:3000
}

www.blog.example.com {
    redir https://blog.example.com{uri} permanent
}
```
:::

::: details အဖြေ ၃
Internet ကနေ reverse proxy ကိုပဲ ရောက်နိုင်သင့်ပါတယ်။ App ရဲ့ port ကို publish လုပ်ရင် HTTPS၊ security header နဲ့ rate limit တွေကို ကျော်သွားပါတယ် — Docker ရဲ့ publish လုပ်ထားတဲ့ port တွေက `ufw` firewall ကိုတောင် ကျော်ပါတယ်။ Proxy က private compose network ကနေ app ကို ရောက်ပါတယ်။
:::

::: details အဖြေ ၄
1. Update တွေ install လုပ် (`apt update && apt upgrade`) ပြီး unattended security upgrade တွေကို ဖွင့်ပါ။
2. sudo ပါတဲ့ non-root user တစ်ယောက် ဆောက်ပြီး SSH key နဲ့ပဲ login ဝင်ကာ root login နဲ့ password authentication ကို ပိတ်ပါ။
3. SSH၊ 80 နဲ့ 443 ကိုပဲ ခွင့်ပြုတဲ့ firewall ကို ဖွင့်ပါ။
4. Docker ကို install လုပ်ပါ (ပြီးတော့ ကိုယ့် user ကို `docker` group ထဲ ထည့်ပါ)။

လုပ်သင့်တာတွေ ထပ်ရှိသေးတယ်: timezone သတ်မှတ်၊ backup setup လုပ်ပြီး provider ရဲ့ monitoring ကို ဖွင့်ပါ။
:::
