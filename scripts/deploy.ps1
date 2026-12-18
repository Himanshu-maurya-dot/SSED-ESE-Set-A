param(
    [Parameter(Mandatory=$false)]
    [string]$DockerHubUser = "himanshu-maurya-dot"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

docker build -t "$DockerHubUser/bookstore-backend:1.0.0" ./backend
docker build -t "$DockerHubUser/bookstore-frontend:1.0.1" ./frontend
docker push "$DockerHubUser/bookstore-backend:1.0.0"
docker push "$DockerHubUser/bookstore-frontend:1.0.1"

kubectl apply -f k8s
kubectl rollout status deployment/backend -n bookstore
kubectl rollout status deployment/frontend -n bookstore
kubectl rollout status deployment/postgres -n bookstore
