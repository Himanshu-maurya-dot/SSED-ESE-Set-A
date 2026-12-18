$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root "screenshots"
New-Item -ItemType Directory -Force -Path $out | Out-Null

kubectl get pods,svc,pvc -n bookstore | Out-File (Join-Path $out "01-kubernetes-resources.txt") -Encoding utf8
kubectl get endpoints backend -n bookstore | Out-File (Join-Path $out "02-backend-endpoint.txt") -Encoding utf8

kubectl port-forward -n bookstore service/frontend 8080:80 *> (Join-Path $out "frontend-port-forward.log") &
$frontendJob = $LASTEXITCODE
Start-Sleep -Seconds 3
try {
    Invoke-RestMethod http://127.0.0.1:8080/api/books | ConvertTo-Json -Depth 5 |
        Out-File (Join-Path $out "03-books.json") -Encoding utf8
    Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8080/api/orders `
        -ContentType "application/json" -Body '{"bookIds":[1]}' |
        ConvertTo-Json -Depth 5 | Out-File (Join-Path $out "04-order.json") -Encoding utf8
} finally {
    Get-Job | Stop-Job -PassThru | Remove-Job
}
