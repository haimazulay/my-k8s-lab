# my-k8s-lab

A small Flask service deployed to Kubernetes with the core building blocks wired together the way they are in production: Namespace, ConfigMap, Secret, Deployment with health probes and resource limits, Service and an NGINX Ingress.

## What it shows

| Concern | How |
|---|---|
| Configuration | `APP_MESSAGE` and `APP_ENV` come from a **ConfigMap** and are injected as env vars |
| Secrets | `API_TOKEN` comes from a **Secret** created with `kubectl`, never committed. The app only reports *whether* it is set |
| Health | `/healthz` is used by both **readiness** and **liveness** probes |
| Resources | CPU/memory **requests and limits** on the container |
| Networking | ClusterIP **Service** behind an **Ingress** on `my-k8s-lab.local` |
| Isolation | Everything lives in its own `my-k8s-lab` **namespace** |

```
Ingress (my-k8s-lab.local)
   └── Service my-k8s-lab-service :5000
         └── Deployment my-k8s-lab-deployment
               ├── env ← ConfigMap my-k8s-lab-config
               └── env ← Secret    my-k8s-lab-secret
```

## Run it

Requires a local cluster (Docker Desktop Kubernetes, kind or minikube) with the NGINX ingress controller.

```bash
# 1. Build the image (local cluster uses it with imagePullPolicy: IfNotPresent)
docker build -t my-k8s-lab .

# 2. Namespace and config
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml

# 3. Secret - created from the command line, not from a file in git
kubectl -n my-k8s-lab create secret generic my-k8s-lab-secret \
  --from-literal=API_TOKEN=<your-token>

# 4. Workload, service and ingress
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/ingress.yaml

# 5. Check
kubectl -n my-k8s-lab rollout status deploy/my-k8s-lab-deployment
kubectl -n my-k8s-lab port-forward svc/my-k8s-lab-service 5000:5000
curl http://localhost:5000/
```

Expected response:

```json
{"app": "my-k8s-lab", "env": "kubernetes", "message": "Hello from ConfigMap in my-k8s-lab", "api_token_configured": true}
```

`k8s/secret.example.yaml` shows the Secret's shape for reference; the real `k8s/secret.yaml` is git-ignored.

## Files

```
app.py                 Flask app: / and /healthz
Dockerfile             python:3.11-slim image
k8s/namespace.yaml
k8s/configmap.yaml
k8s/secret.example.yaml
k8s/deployment.yaml    probes + resource limits
k8s/service.yaml
k8s/ingress.yaml
```
