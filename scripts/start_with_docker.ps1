param(
  [switch]$FollowLogs
)
function ExitWith($code, $msg){ Write-Host $msg; exit $code }
try{ Get-Command docker -ErrorAction Stop } catch { ExitWith 2 "Docker CLI not found. Install Docker Desktop or the Docker Engine and re-run." }
Write-Host "Docker found:" (docker --version)
Write-Host "Building and starting containers..."
docker compose up --build -d
$max=60
$wait=0
Write-Host "Waiting for backend health endpoint http://localhost:8000/profiles ..."
while ($wait -lt $max) {
  try {
    $r = Invoke-WebRequest -Uri http://localhost:8000/profiles -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
    Write-Host "Backend healthy: $($r.StatusCode)"
    break
  } catch {
    Start-Sleep -Seconds 2
    $wait++
    Write-Host -NoNewline '.'
  }
}
if ($wait -ge $max) { Write-Host "Backend did not become healthy after $($max*2) seconds. Inspect logs with: docker compose logs backend" }
else {
  Write-Host "Opening frontend at http://localhost:3000"
  Start-Process "http://localhost:3000"
}
Write-Host "Useful commands:"
Write-Host "  docker compose logs -f backend    # follow backend logs"
Write-Host "  docker compose logs -f frontend   # follow frontend logs"
Write-Host "  docker compose down --volumes --remove-orphans    # stop and remove volumes"
if ($FollowLogs) { docker compose logs -f }
