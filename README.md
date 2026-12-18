# Online Bookstore: Kubernetes Deployment and Monitoring

This project deploys the supplied React, Node.js/Express, and PostgreSQL application on Kubernetes and monitors it with Prometheus and Grafana.

## Repository

- Fork: https://github.com/Himanshu-maurya-dot/SSED-ESE-Set-A
- Original: https://github.com/atindeRR/SSED-ESE-Set-A

## Components

- React/Vite frontend served by nginx
- Express backend with `/health`, `/ready`, `/metrics`, `/api/books`, and `/api/orders`
- PostgreSQL with a persistent volume claim
- Prometheus with Kubernetes endpoint discovery
- Grafana with Prometheus data source, dashboard, and 5xx alert rule

## Container Images

Replace `himanshu-maurya-dot` if using another Docker Hub account:

- `himanshu-maurya-dot/bookstore-backend:1.0.0`
- `himanshu-maurya-dot/bookstore-frontend:1.0.1`

For this verified Kind deployment, the images were also loaded directly from the
local Docker daemon and pushed to the lab's local registry:

- `localhost:5000/bookstore-backend:1.0.0`
- `localhost:5000/bookstore-frontend:1.0.1`

Docker Hub push was attempted but denied because this machine did not have
working Docker Hub credentials. The local-registry images are usable only from
this Docker/Kind host and are not public registry links.

Docker Desktop screenshot evidence is included in `screenshots/26-28-*.png`.
The image inventory shows local image tags. The two container-log screenshots
are failed standalone `docker run` attempts: the frontend could not resolve the
`backend` service name outside a shared container network, and the backend tried
to connect to PostgreSQL on its own `localhost`. These troubleshooting captures
are not the final deployment state; the Kubernetes Pods and backend scrape were
verified healthy using the Kubernetes Service DNS configuration.

Build and push:

```powershell
docker login
docker build -t himanshu-maurya-dot/bookstore-backend:1.0.0 ./backend
docker build -t himanshu-maurya-dot/bookstore-frontend:1.0.1 ./frontend
docker push himanshu-maurya-dot/bookstore-backend:1.0.0
docker push himanshu-maurya-dot/bookstore-frontend:1.0.1
```

## Docker Compose verification

```powershell
docker compose up --build -d
Start-Process http://localhost:8080
docker compose down
```

## Kubernetes deployment

Enable Kubernetes in Docker Desktop or start Minikube/Kind. Then run:

```powershell
kubectl apply -f k8s
kubectl get pods,svc,pvc -n bookstore
kubectl rollout status deployment/postgres -n bookstore
kubectl rollout status deployment/backend -n bookstore
kubectl rollout status deployment/frontend -n bookstore
```

The frontend is available through NodePort `30080`:

- Docker Desktop: http://localhost:30081
- Minikube: `minikube service frontend -n bookstore --url`
- Optional Ingress: http://bookstore.local (requires an installed nginx ingress controller and a hosts/DNS mapping; not configured/verified in the current Kind cluster)

Prometheus: http://localhost:30091

Grafana: http://localhost:30301

- Username: `admin`
- Password: `admin`

The local URLs use NodePort, so no cloud provider is required.

When Docker Desktop or Kind does not publish NodePorts to Windows, start the
exact host-access port forwards instead:

```powershell
kubectl port-forward -n bookstore service/frontend 30081:80
kubectl port-forward -n bookstore service/prometheus 30091:9090
kubectl port-forward -n bookstore service/grafana 30301:3000
```

Then open:

- http://localhost:30081
- http://localhost:30091
- http://localhost:30301

These are local-only URLs on the computer running Docker/Kind; they are not
public links for another computer. The detached port-forward processes survive
closing this editor/chat tab, but not stopping Docker Desktop, Kind, Windows, or
the forwards themselves. Restart the three `kubectl port-forward` commands
above after a cluster restart or a forwarded Pod restart.

These `kubectl port-forward` processes remain running intentionally; stop the
matching terminal/session only when the access is no longer needed.

## Application verification

```powershell
kubectl port-forward -n bookstore service/frontend 8080:80
```

Open http://localhost:8080. Verify the book catalogue loads and place a demo order.

API checks:

```powershell
Invoke-RestMethod http://localhost:8080/api/books
Invoke-RestMethod -Method Post -Uri http://localhost:8080/api/orders `
  -ContentType "application/json" -Body '{"bookIds":[1]}'
Invoke-RestMethod http://localhost:8080/metrics
```

## Monitoring setup

Prometheus configuration is in `prometheus/prometheus.yml` and `k8s/09-prometheus.yaml`.

In Prometheus, open **Status > Targets** and confirm `bookstore-backend` is `UP`.

PromQL queries:

```promql
# 1. HTTP request rate
sum(rate(http_requests_total[5m]))

# 2. HTTP requests grouped by status code
sum by (status_code) (http_requests_total)

# 3. CPU usage in the bookstore namespace
sum(rate(container_cpu_usage_seconds_total{namespace="bookstore", container!="", container!="POD"}[5m]))
```

Interpretation:

- Request rate is the sum of HTTP requests per second over five-minute windows.
- Status-code totals show traffic distribution by response class.
- The CPU query shows total container CPU consumption in `bookstore`.

Grafana data source:

- Name: `Prometheus`
- UID: `prometheus`
- URL: `http://prometheus:9090`

Import `grafana/online-bookstore-dashboard.json`. The dashboard title is **Online Bookstore Monitoring** and contains:

1. HTTP Request Rate
2. HTTP Requests by Status Code
3. Backend CPU Usage (from `process_cpu_seconds_total`)
4. Backend Availability (Prometheus `up` for `bookstore-backend`)

## Alert rule

The rule in `grafana/alert-rules.yml` raises `Online Bookstore 5xx Error Rate Above 5 Percent` when:

```promql
sum(rate(http_requests_total{status_code=~"5.."}[5m]))
/
clamp_min(sum(rate(http_requests_total[5m])), 0.001) * 100
```

The rule also requires `sum(rate(http_requests_total[5m])) > 0.05`
(approximately 15 requests per five minutes) to avoid alerting on idle or
near-idle traffic. Evaluation interval: 1 minute. Pending duration: 2 minutes.
No-data state is `OK`.

The sample container CPU query in the question returns no series in this Kind
setup because cAdvisor/container CPU metrics are not exposed to Prometheus.
The dashboard therefore uses the backend process CPU counter exported by
`prom-client`; it is measured in CPU cores and is visible without adding a
cluster-wide privileged cAdvisor deployment.

Controlled alert test:

```powershell
kubectl port-forward -n bookstore service/backend 3000:3000
1..20 | ForEach-Object { Invoke-WebRequest -SkipHttpErrorCheck http://localhost:3000/api/test/500 }
```

After traffic has run for at least two minutes, observe the rule state in Grafana.

## Evidence

Save screenshots under `screenshots/` showing:

1. `kubectl get pods,svc,pvc -n bookstore`
2. frontend catalogue and successful demo order
3. backend `/metrics` output
4. Prometheus target `UP`
5. each Grafana panel
6. 5xx alert rule and evaluation state

The helper script creates command-output evidence:

```powershell
./scripts/capture-evidence.ps1
```

Generate the reviewed submission PDF (Python 3 required):

```powershell
py -m pip install --user "reportlab<5" "pillow<13" pygments
py scripts/create-submission-pdf.py
```

The generated `Online-Bookstore-Kubernetes-Submission.pdf` includes the tested
URLs, implementation review, frontend/backend source and Dockerfile screenshots
with explanations, Docker Desktop image inventory and clearly labeled standalone
container troubleshooting screenshots, order input/output screenshots, Prometheus
target, dashboard, alert evidence, and known limitations.
