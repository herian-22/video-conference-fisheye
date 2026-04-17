# Script to build and extract the AArch64 executable via Docker

Write-Host "Started building Docker image for AArch64..." -ForegroundColor Cyan
docker buildx build --platform linux/arm64 -t vidcon-aarch64-builder -f Dockerfile.aarch64 .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker build failed!" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "Build completed! Now running PyInstaller inside the container..." -ForegroundColor Green
docker rm temp_builder 2>$null
docker run --name temp_builder --platform linux/arm64 vidcon-aarch64-builder

Write-Host "Extracting the executable..." -ForegroundColor Green
if (Test-Path "dist_aarch64") { Remove-Item -Recurse -Force "dist_aarch64" }
New-Item -ItemType Directory -Force -Path "dist_aarch64" | Out-Null
docker cp "temp_builder:/app/dist" "./dist_aarch64"
docker rm temp_builder | Out-Null

Write-Host "Done! Your AArch64 executable is located in the 'dist_aarch64' folder." -ForegroundColor Green
