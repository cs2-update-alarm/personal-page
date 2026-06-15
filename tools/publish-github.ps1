param(
  [string]$Repository = "personal-page"
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot

function Get-GitHubCredential {
  $inputText = "protocol=https`nhost=github.com`n`n"
  $output = $inputText | git credential fill
  $values = @{}

  foreach ($line in $output) {
    if ($line -match "^([^=]+)=(.*)$") {
      $values[$matches[1]] = $matches[2]
    }
  }

  if (-not $values.username -or -not $values.password) {
    throw "GitHub credential was not returned after login."
  }

  return $values
}

function Invoke-GitHubApi {
  param(
    [ValidateSet("GET", "POST", "PUT")]
    [string]$Method,
    [string]$Path,
    [hashtable]$Headers,
    [object]$Body
  )

  $parameters = @{
    Uri = "https://api.github.com$Path"
    Method = $Method
    Headers = $Headers
  }

  if ($null -ne $Body) {
    $parameters.ContentType = "application/json"
    $parameters.Body = $Body | ConvertTo-Json -Depth 10
  }

  Invoke-RestMethod @parameters
}

Write-Host "Opening GitHub device authorization..." -ForegroundColor Cyan
git credential-manager github login --device --force
if ($LASTEXITCODE -ne 0) {
  throw "GitHub login did not complete."
}

$credential = Get-GitHubCredential
$owner = $credential.username
$headers = @{
  Authorization = "Bearer $($credential.password)"
  Accept = "application/vnd.github+json"
  "X-GitHub-Api-Version" = "2022-11-28"
  "User-Agent" = "Xiang-Wenhao-Portfolio-Publisher"
}

$repositoryPath = "/repos/$owner/$Repository"
$repositoryExists = $true

try {
  Invoke-GitHubApi -Method GET -Path $repositoryPath -Headers $headers | Out-Null
} catch {
  if ($_.Exception.Response.StatusCode.value__ -ne 404) {
    throw
  }
  $repositoryExists = $false
}

if (-not $repositoryExists) {
  Write-Host "Creating public repository $owner/$Repository..." -ForegroundColor Cyan
  Invoke-GitHubApi -Method POST -Path "/user/repos" -Headers $headers -Body @{
    name = $Repository
    description = "Xiang Wenhao personal brand and visual design portfolio"
    private = $false
    has_issues = $false
    has_projects = $false
    has_wiki = $false
  } | Out-Null
}

git add .gitignore README.md .github/workflows/pages.yml tools/build-site.mjs tools/publish-github.ps1
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
  git commit -m "Add automatic GitHub Pages deployment"
  if ($LASTEXITCODE -ne 0) {
    throw "Could not commit the deployment configuration."
  }
}

$originUrl = git remote get-url origin 2>$null
if ($LASTEXITCODE -eq 0 -and $originUrl -match "gitee\.com") {
  if (-not (git remote | Select-String -SimpleMatch "gitee")) {
    git remote rename origin gitee
  }
}

$githubUrl = "https://github.com/$owner/$Repository.git"
if (git remote | Select-String -SimpleMatch "origin") {
  git remote set-url origin $githubUrl
} else {
  git remote add origin $githubUrl
}

Write-Host "Pushing the site and deployment workflow..." -ForegroundColor Cyan
git push -u origin main
if ($LASTEXITCODE -ne 0) {
  throw "Git push failed."
}

try {
  Invoke-GitHubApi -Method POST -Path "$repositoryPath/pages" -Headers $headers -Body @{
    build_type = "workflow"
  } | Out-Null
} catch {
  $statusCode = $_.Exception.Response.StatusCode.value__
  if ($statusCode -notin 409, 422) {
    throw
  }
  Invoke-GitHubApi -Method PUT -Path "$repositoryPath/pages" -Headers $headers -Body @{
    build_type = "workflow"
  } | Out-Null
}

Invoke-GitHubApi -Method POST -Path "$repositoryPath/actions/workflows/pages.yml/dispatches" -Headers $headers -Body @{
  ref = "main"
} | Out-Null

$run = $null
for ($attempt = 0; $attempt -lt 60; $attempt++) {
  Start-Sleep -Seconds 5
  $runs = Invoke-GitHubApi -Method GET -Path "$repositoryPath/actions/workflows/pages.yml/runs?branch=main&per_page=1" -Headers $headers
  $run = $runs.workflow_runs | Select-Object -First 1

  if ($run -and $run.status -eq "completed") {
    break
  }

  if ($run) {
    Write-Host "Deployment status: $($run.status)" -ForegroundColor DarkGray
  }
}

if (-not $run -or $run.conclusion -ne "success") {
  $actionsUrl = "https://github.com/$owner/$Repository/actions"
  throw "The repository was pushed, but deployment has not succeeded yet. Check $actionsUrl"
}

$siteUrl = "https://$owner.github.io/$Repository/"
Write-Host ""
Write-Host "Portfolio published successfully:" -ForegroundColor Green
Write-Host $siteUrl -ForegroundColor Green
Write-Host "Future pushes to main will update this same URL automatically."
