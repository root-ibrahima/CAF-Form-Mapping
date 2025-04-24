$tag = "registry.gitlab.com/ohlone1/autocomplete/caf-form-mapping-v1/backend-ci:latest"

Write-Host "Building Docker image..."
docker build -f backend-ci.Dockerfile -t caf-backend-ci:latest .

if ($LASTEXITCODE -ne 0) {
    Write-Error "Docker build failed. Aborting..."
    exit 1
}

Write-Host "Tagging image..."
docker tag caf-backend-ci:latest $tag

Write-Host "Pushing image to GitLab Registry..."
docker push $tag

if ($LASTEXITCODE -eq 0) {
    Write-Host "Image successfully pushed to $tag"
} else {
    Write-Error "Push failed."
}
