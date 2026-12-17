# DevOps Lab: Chai Stall and Kubernetes Bookstore

This repository holds two DevOps practicals:

1. **Chai Stall**: a Flask + PostgreSQL ordering app with Git, GitHub Actions, Docker and Docker Compose.
2. **Bookstore on Kubernetes**: a small Flask app deployed with a Deployment, Service, ConfigMap, Secret, Job and CronJob.

## Repository layout

| Path | Purpose |
| --- | --- |
| `app.py`, `wsgi.py`, `requirements.txt` | Chai Stall application (Flask, PostgreSQL) |
| `tests/` | pytest tests run by CI |
| `Dockerfile` | Image for Chai Stall (Python 3.12 slim, Gunicorn, non-root user) |
| `docker-compose.yml` | Chai Stall + PostgreSQL stack with a network and a persistent volume |
| `.github/workflows/ci.yml` | GitHub Actions workflow |
| `bookstore/` | Bookstore app source and Dockerfile (Kubernetes practical) |
| `k8s/` | Kubernetes manifests |

## 1. Chai Stall

### API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | App status |
| GET | `/health` | Checks the database connection |
| GET | `/menu` | Lists menu items |
| POST | `/orders` | Creates an order: `{"customer": "...", "menu_id": 1, "quantity": 2}` |
| GET | `/orders` | Lists orders with item name and total |

### Run with Docker Compose

    docker compose up -d
    curl http://localhost:5000/health
    curl http://localhost:5000/menu
    curl -X POST http://localhost:5000/orders -H "Content-Type: application/json" \
         -d '{"customer":"Omkaar","menu_id":1,"quantity":2}'
    curl http://localhost:5000/orders
    docker compose down          # data is kept in the pgdata volume

Compose details:

- `web` (the app) and `db` (PostgreSQL 16) share the bridge network `chai-net`. The app reaches the database at host `db`.
- The named volume `pgdata` stores the database files, so data survives `docker compose down` (use `-v` to delete it).
- `web` starts only after the `db` health check passes.

### Run the tests locally

    python -m venv .venv
    .venv/Scripts/pip install -r requirements.txt     # Linux/macOS: .venv/bin/pip
    .venv/Scripts/python -m pytest -q

### CI

`.github/workflows/ci.yml` runs on every push and pull request. It installs the dependencies, checks that the app compiles, runs the tests and builds the Docker image.

### Docker image

    docker pull omkaartehckie/chai-stall:1.0.0

Docker Hub: <https://hub.docker.com/r/omkaartehckie/chai-stall>

## 2. Bookstore on Kubernetes

The manifests in `k8s/` deploy the bookstore app into the `bookstore` namespace. The image is `omkaartehckie/bookstore:1.0.0` (<https://hub.docker.com/r/omkaartehckie/bookstore>).

| File | Resource |
| --- | --- |
| `namespace.yaml` | Namespace `bookstore` |
| `configmap.yaml` | `APP_MODE` and `WELCOME_MESSAGE` settings |
| `secret.yaml` | Sample `DB_PASSWORD` (a made-up value for the practical, not a real credential) |
| `deployment.yaml` | 3 replicas with probes and resource limits; loads the ConfigMap and Secret as environment variables |
| `service.yaml` | ClusterIP Service on port 80 forwarding to container port 5000 |
| `job.yaml` | One-time database check (`dbcheck.py`) |
| `cronjob.yaml` | Housekeeping task every 2 minutes |
| `service-broken.yaml` | Deliberately broken Service (wrong selector and `targetPort`) used for the troubleshooting exercise |

### Deploy

    kubectl apply -f k8s/namespace.yaml
    kubectl apply -f k8s/configmap.yaml -f k8s/secret.yaml
    kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
    kubectl -n bookstore rollout status deployment/bookstore
    kubectl -n bookstore get pods,svc

    kubectl apply -f k8s/job.yaml
    kubectl -n bookstore logs job/bookstore-db-check
    kubectl apply -f k8s/cronjob.yaml
    kubectl -n bookstore get cronjob

### Try the app

    kubectl -n bookstore port-forward svc/bookstore-svc 18081:80
    # open http://localhost:18081

### Troubleshooting exercise

    kubectl apply -f k8s/service-broken.yaml
    kubectl -n bookstore get endpoints bookstore-svc       # empty: selector does not match
    kubectl -n bookstore describe svc bookstore-svc
    kubectl -n bookstore get pods --show-labels            # Pods are labelled app=bookstore
    kubectl apply -f k8s/service.yaml                      # fixes selector and targetPort

### Clean up

    kubectl delete namespace bookstore

### Rebuild the bookstore image

    docker build -t omkaartehckie/bookstore:1.0.0 bookstore/
    docker push omkaartehckie/bookstore:1.0.0
