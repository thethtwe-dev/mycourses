# CI/CD Pipeline များ

လက်နဲ့ deploy လုပ်တာ — `ssh`၊ `git pull`၊ `docker build`၊ မျှော်လင့် — က အလုပ်မလုပ်တော့တဲ့အထိ အလုပ်လုပ်ပါတယ်။ **CI/CD pipeline** က deployment တိုင်းကို တူညီစေပါတယ်: test လုပ်၊ build လုပ်ပြီး အလိုအလျောက် ပို့ပါတယ်။

```
 git push ─▶ ① test ─▶ ② build image ─▶ ③ push to registry ─▶ ④ deploy to server
             (CI)        (tagged with      (ghcr.io)             (ssh + compose pull/up)
                          the commit)
```

GitHub Actions အခြေခံတွေကို [Git course](/my/git/advanced/03-github-actions) မှာ သင်ခဲ့ပြီးပါပြီ။ ဒီမှာ container ထဲ ထည့်ထားတဲ့ app အတွက် pipeline အပြည့်အစုံ တစ်ခု တည်ဆောက်ပါမယ်။

## Container registry များ

Registry က server တွေ pull လုပ်နိုင်အောင် ကိုယ့် image တွေကို သိမ်းပါတယ်:

| Registry | Address | မှတ်ချက် |
|---|---|---|
| GitHub Container Registry | `ghcr.io/OWNER/IMAGE` | Public image တွေအတွက် အခမဲ့၊ GitHub Actions နဲ့ ပေါင်းစပ်ထား |
| Docker Hub | `docker.io/USER/IMAGE` | Default registry |
| Cloud registry များ | AWS ECR, Google Artifact Registry, Azure ACR | ကိုယ့် cloud server တွေနဲ့ နီး |

နားလည်ဖို့ လက်နဲ့ push လုပ်ခြင်း:

```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u thethtwe-dev --password-stdin
docker build -t ghcr.io/thethtwe-dev/shortener:1.0.0 .
docker push ghcr.io/thethtwe-dev/shortener:1.0.0
```

## Pipeline

```yaml
# .github/workflows/deploy.yml
name: Test, build & deploy

on:
  push:
    branches: [main]
  pull_request:

env:
  IMAGE: ghcr.io/${{ github.repository }}       # e.g. ghcr.io/thethtwe-dev/shortener

jobs:
  # ① run the tests on every push and pull request
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.13'
          cache: pip
      - run: pip install -r requirements.txt pytest
      - run: pytest -v

  # ② + ③ build the image and push it — only for main
  build:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write                           # allowed to push to ghcr.io
    outputs:
      tag: ${{ steps.vars.outputs.tag }}
    steps:
      - uses: actions/checkout@v4
      - id: vars
        run: echo "tag=sha-${GITHUB_SHA::7}" >> "$GITHUB_OUTPUT"
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: |
            ${{ env.IMAGE }}:${{ steps.vars.outputs.tag }}
            ${{ env.IMAGE }}:latest
          cache-from: type=gha                  # reuse layers between runs
          cache-to: type=gha,mode=max

  # ④ deploy that exact image to the server
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: production                     # can require a manual approval in GitHub settings
    steps:
      - name: Deploy over SSH
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.DEPLOY_HOST }}
          username: deploy
          key: ${{ secrets.DEPLOY_SSH_KEY }}
          script: |
            cd /srv/shortener
            sed -i "s/^APP_VERSION=.*/APP_VERSION=${{ needs.build.outputs.tag }}/" .env
            docker compose -f compose.prod.yaml pull api
            docker compose -f compose.prod.yaml up -d api
            docker image prune -f
      - name: Smoke test
        run: |
          for i in $(seq 1 20); do
            curl -fsS https://s.example.com/health && exit 0
            sleep 3
          done
          echo "health check failed after deploy" && exit 1
```

အပိုင်းတစ်ခုချင်းက အာမခံတာတွေ:

- **ပျက်နေတာ ဘာမှ deploy မဖြစ်ဘူး:** `build` က `test` ကို လိုပြီး `deploy` က `build` ကို လိုတယ်။
- **Pull request တွေကို test လုပ်ပေမဲ့ ဘယ်တော့မှ deploy မလုပ်ဘူး:** `if: github.ref == 'refs/heads/main'`။
- **Image တိုင်းကို ခြေရာခံလို့ရတယ်:** `sha-3c16517` လို့ tag လုပ်ထားတာမို့ ဘယ် commit run နေလဲ အတိအကျ အမြဲ သိတယ် — rollback လုပ်တာက ရှေ့ tag ကို deploy လုပ်ရုံပါပဲ။
- **Smoke test** က deploy ပြီးနောက် live site ကို စစ်ပြီး ပိတ်နေရင် pipeline ကို fail ဖြစ်စေ (ပြီးတော့ ကိုယ့်ကို အသိပေး) ပါတယ်။

## Pipeline အတွက် secret များ

Repository မှာ: **Settings → Secrets and variables → Actions**:

| Secret | Value |
|---|---|
| `DEPLOY_HOST` | Server ရဲ့ IP ဒါမှမဟုတ် hostname |
| `DEPLOY_SSH_KEY` | Public key က server ရဲ့ `~deploy/.ssh/authorized_keys` ထဲမှာ ရှိတဲ့ **သီးသန့်** private SSH key |

`GITHUB_TOKEN` ကို အလိုအလျောက် ပေးပါတယ်။ Server က ghcr.io ကနေ pull လုပ်ပါတယ် — private image တွေအတွက် read-only token နဲ့ server ကို တစ်ခါ login ဝင်ထားပါ: `docker login ghcr.io`။

::: tip Environment နဲ့ approval များ
`environment: production` က deploy မလုပ်ခင် လက်နဲ့ approval လိုအပ်အောင်၊ ဘယ် branch တွေ deploy လုပ်ခွင့်ရှိလဲ ကန့်သတ်ဖို့နဲ့ production secret တွေကို staging secret တွေနဲ့ သီးခြားထားဖို့ ခွင့်ပေးပါတယ် (**Settings → Environments**)။
:::

## Tag တွေနဲ့ release များ

တချို့ အဖွဲ့တွေက `main` ကို commit တိုင်း deploy လုပ်ပါတယ် (continuous deployment)။ တချို့ကတော့ **release** တွေကို deploy လုပ်ပါတယ်: `v1.4.0` လို tag တစ်ခု push လုပ်ရင် workflow က `shortener:1.4.0` ကို build လုပ်ပါတယ်:

```yaml
on:
  push:
    tags: ['v*.*.*']

jobs:
  release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
      packages: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.ref_name }}
      - run: gh release create "${{ github.ref_name }}" --generate-notes
        env:
          GH_TOKEN: ${{ github.token }}
```

## SSH deploy ထက် ကျော်လွန်ပြီး

Pipeline ပုံစံ တူတူက ဘယ် platform နဲ့မဆို အလုပ်လုပ်ပါတယ် — အဆင့် ④ ပဲ ပြောင်းပါတယ်:

| Platform | Deploy အဆင့် |
|---|---|
| Google Cloud Run | `gcloud run deploy shortener --image $IMAGE:$TAG` |
| Fly.io | `flyctl deploy --image $IMAGE:$TAG` |
| Kubernetes | `kubectl set image deployment/shortener app=$IMAGE:$TAG` (ဒါမှမဟုတ် Argo CD နဲ့ GitOps) |

## လေ့ကျင့်ခန်းများ

1. `build` job ထဲကို Trivy နဲ့ image ကို critical vulnerability တွေအတွက် scan လုပ်ပြီး တွေ့ရင် job ကို fail ဖြစ်စေတဲ့ step တစ်ခု ထည့်ပါ။
2. Pull request တွေကလည်း image ကို **build** လုပ်အောင် (Dockerfile error တွေ ဖမ်းဖို့) ဒါပေမဲ့ push မလုပ်အောင် pipeline ကို ပြောင်းပါ။
3. Deploy တစ်ခု ထွက်သွားပြီး smoke test fail ဖြစ်ပါတယ်။ Service ကို ပြန်ကောင်းအောင် အမြန်ဆုံး ဘေးကင်းတဲ့ နည်းက ဘာလဲ?

## အဖြေများ

::: details အဖြေ ၁
```yaml
      - uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: ${{ env.IMAGE }}:${{ steps.vars.outputs.tag }}
          severity: CRITICAL
          exit-code: '1'
          ignore-unfixed: true
```
`build-push-action` ရဲ့ နောက်မှာ ထားပါ (ဒါမှမဟုတ် `load: true` နဲ့ အရင် build ပြီး push မလုပ်ခင် scan လုပ်ပါ)။
:::

::: details အဖြေ ၂
`build` ကနေ `if:` ကို ဖယ်ပြီး push လုပ်တာကို condition ပါအောင် လုပ်ပါ:

```yaml
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: ${{ github.ref == 'refs/heads/main' }}
          tags: ${{ env.IMAGE }}:${{ steps.vars.outputs.tag }}
```
`deploy` job မှာ `if: github.ref == 'refs/heads/main'` ကို ထားပါ။ (Fork တွေက pull request တွေအတွက် `packages: write` ဘယ်လိုပဲ မရပါဘူး — PR တွေကနေ push မလုပ်ရတဲ့ နောက်ထပ် အကြောင်းရင်းပါ။)
:::

::: details အဖြေ ၃
**ရှေ့ image tag ကို rollback လုပ်ပါ** — server ပေါ်မှာ `APP_VERSION` ကို နောက်ဆုံး ကောင်းခဲ့တဲ့ `sha-…` tag ပြန်ထားပြီး `docker compose up -d api` (ဒါမှမဟုတ် ရှေ့က အောင်မြင်ခဲ့တဲ့ deploy job ကို ပြန် run) ပါ။ Service ပြန်ကောင်းပြီးမှ ပျက်နေတဲ့ version ကို စုံစမ်းပါ။ Image တိုင်းမှာ unique ဖြစ်ပြီး မပြောင်းလဲတဲ့ tag ရှိလို့သာ ဒါက အလုပ်ဖြစ်တာပါ။
:::
