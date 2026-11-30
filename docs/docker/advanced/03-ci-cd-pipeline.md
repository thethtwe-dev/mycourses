# CI/CD Pipelines

Deploying by hand — `ssh`, `git pull`, `docker build`, hope — works until it doesn't. A **CI/CD pipeline** makes every deployment the same: tested, built, and shipped automatically.

```
 git push ─▶ ① test ─▶ ② build image ─▶ ③ push to registry ─▶ ④ deploy to server
             (CI)        (tagged with      (ghcr.io)             (ssh + compose pull/up)
                          the commit)
```

You learned the basics of GitHub Actions in the [Git course](/git/advanced/03-github-actions). Here we build a full pipeline for a containerized app.

## Container registries

A registry stores your images so servers can pull them:

| Registry | Address | Notes |
|---|---|---|
| GitHub Container Registry | `ghcr.io/OWNER/IMAGE` | Free for public images; integrated with GitHub Actions |
| Docker Hub | `docker.io/USER/IMAGE` | The default registry |
| Cloud registries | AWS ECR, Google Artifact Registry, Azure ACR | Close to your cloud servers |

Manual push, for understanding:

```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u thethtwe-dev --password-stdin
docker build -t ghcr.io/thethtwe-dev/shortener:1.0.0 .
docker push ghcr.io/thethtwe-dev/shortener:1.0.0
```

## The pipeline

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

What each part guarantees:

- **Nothing broken is deployed:** `build` needs `test`; `deploy` needs `build`.
- **Pull requests are tested but never deployed:** `if: github.ref == 'refs/heads/main'`.
- **Every image is traceable:** tagged `sha-3c16517`, so you always know exactly which commit is running — and rolling back means deploying the previous tag.
- **A smoke test** checks the live site after deploying, and fails the pipeline (and notifies you) if it's down.

## Secrets for the pipeline

In the repository: **Settings → Secrets and variables → Actions**:

| Secret | Value |
|---|---|
| `DEPLOY_HOST` | The server's IP or hostname |
| `DEPLOY_SSH_KEY` | A **dedicated** private SSH key whose public key is in the server's `~deploy/.ssh/authorized_keys` |

`GITHUB_TOKEN` is provided automatically. The server pulls from ghcr.io — for private images, log the server in once with a read-only token: `docker login ghcr.io`.

::: tip Environments and approvals
`environment: production` lets you require a manual approval before deploying, restrict which branches can deploy, and keep production secrets separate from staging ones (**Settings → Environments**).
:::

## Releases with tags

Some teams deploy every commit to `main` (continuous deployment). Others deploy **releases**: push a tag like `v1.4.0`, and a workflow builds `shortener:1.4.0`:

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

## Beyond SSH deploys

The same pipeline shape works with any platform — only step ④ changes:

| Platform | Deploy step |
|---|---|
| Google Cloud Run | `gcloud run deploy shortener --image $IMAGE:$TAG` |
| Fly.io | `flyctl deploy --image $IMAGE:$TAG` |
| Kubernetes | `kubectl set image deployment/shortener app=$IMAGE:$TAG` (or GitOps with Argo CD) |

## Exercises

1. Add a step to the `build` job that scans the image for critical vulnerabilities with Trivy and fails the job if any are found.
2. Change the pipeline so pull requests also **build** the image (to catch Dockerfile errors) but don't push it.
3. A deploy went out and the smoke test failed. What's the fastest safe way to restore service?

## Solutions

::: details Solution 1
```yaml
      - uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: ${{ env.IMAGE }}:${{ steps.vars.outputs.tag }}
          severity: CRITICAL
          exit-code: '1'
          ignore-unfixed: true
```
Place it after `build-push-action` (or build with `load: true` first and scan before pushing).
:::

::: details Solution 2
Remove the `if:` from `build`, and make pushing conditional:

```yaml
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: ${{ github.ref == 'refs/heads/main' }}
          tags: ${{ env.IMAGE }}:${{ steps.vars.outputs.tag }}
```
Keep `if: github.ref == 'refs/heads/main'` on the `deploy` job. (For pull requests from forks, `packages: write` isn't available anyway — another reason not to push from PRs.)
:::

::: details Solution 3
**Roll back to the previous image tag** — set `APP_VERSION` back to the last good `sha-…` tag on the server and `docker compose up -d api` (or re-run the previous successful deploy job). Investigate the broken version afterwards, with service restored. This only works because every image has a unique, immutable tag.
:::
