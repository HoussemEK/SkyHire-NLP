# SkyHire - Azure Container Apps Deployment Script
# Adapted from USER's Bash template

$ErrorActionPreference = "Stop"

# ============================================================
# 1. PARAMETERS & CONTEXT
# ============================================================
$USER_ID = ($env:USERNAME -replace '[^a-zA-Z0-9]', '').ToLower().Substring(0, [math]::Min(10, $env:USERNAME.Length))
$RANDOM_ID = "kvi4"

$RESOURCE_GROUP = "rg-skyhire-prod-$RANDOM_ID"
$LOCATION = "francecentral"
$ACR_NAME = "skyhireacr$USER_ID$RANDOM_ID"

$CONTAINER_APP_NAME = "skyhire-api"
$CONTAINERAPPS_ENV = "skyhire-env"
$IMAGE_NAME = "skyhire-api"
$IMAGE_TAG = "v1"
$TARGET_PORT = 8000

Write-Host "Starting Azure Deployment for $IMAGE_NAME..." -ForegroundColor Cyan

# Ensure we are in the right directory
if (-not (Test-Path "Dockerfile")) {
    Write-Host "Error: Dockerfile not found in current directory." -ForegroundColor Red
    Write-Host "Please run this script from the project root."
    exit 1
}

# ============================================================
# 2. AZURE SETUP & EXTENSIONS
# ============================================================
Write-Host "Checking Azure CLI status..."
if (!(az account show)) {
    Write-Host "Please run 'az login' first." -ForegroundColor Red
    exit 1
}

Write-Host "Verifying 'containerapp' extension..."
az extension add --name containerapp --upgrade -y --only-show-errors

Write-Host "Registering Resource Providers (this might take a minute)..."
az provider register --namespace Microsoft.ContainerRegistry --wait
az provider register --namespace Microsoft.App --wait
az provider register --namespace Microsoft.OperationalInsights --wait

# ============================================================
# 3. RESOURCE CREATION
# ============================================================
Write-Host "Creating Resource Group: $RESOURCE_GROUP ($LOCATION)..."
az group create -n "$RESOURCE_GROUP" -l "$LOCATION" --only-show-errors

Write-Host "Creating Azure Container Registry: $ACR_NAME..."
az acr create `
  --resource-group "$RESOURCE_GROUP" `
  --name "$ACR_NAME" `
  --sku Basic `
  --admin-enabled true `
  --location "$LOCATION" --only-show-errors

$ACR_LOGIN_SERVER = (az acr show --name "$ACR_NAME" --query loginServer -o tsv).Trim()
$ACR_USER = (az acr credential show -n "$ACR_NAME" --query username -o tsv).Trim()
$ACR_PASS = (az acr credential show -n "$ACR_NAME" --query "passwords[0].value" -o tsv).Trim()

# ============================================================
# 4. BUILD & PUSH IMAGE
# ============================================================
Write-Host "Building and Pushing Docker Image..."
$FULL_IMAGE_NAME = "${ACR_LOGIN_SERVER}/${IMAGE_NAME}:${IMAGE_TAG}"

az acr login --name "$ACR_NAME"
docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" .
docker tag "${IMAGE_NAME}:${IMAGE_TAG}" "$FULL_IMAGE_NAME"
docker tag "${IMAGE_NAME}:${IMAGE_TAG}" "${ACR_LOGIN_SERVER}/${IMAGE_NAME}:latest"
docker push "$FULL_IMAGE_NAME"
docker push "${ACR_LOGIN_SERVER}/${IMAGE_NAME}:latest"

# ============================================================
# 5. LOGGING & ENVIRONMENT
# ============================================================
$LAW_NAME = "law-skyhire-$USER_ID"
Write-Host "Setting up Log Analytics: $LAW_NAME..."
az monitor log-analytics workspace create -g "$RESOURCE_GROUP" -n "$LAW_NAME" -l "$LOCATION" --only-show-errors

$LAW_ID = (az monitor log-analytics workspace show -g "$RESOURCE_GROUP" -n "$LAW_NAME" --query customerId -o tsv).Trim()
$LAW_KEY = (az monitor log-analytics workspace get-shared-keys -g "$RESOURCE_GROUP" -n "$LAW_NAME" --query primarySharedKey -o tsv).Trim()

Write-Host "Checking for existing Container Apps Environment in $LOCATION..."
$EXISTING_ENV = az containerapp env list --query "[?location=='$LOCATION'] | [0]" -o json | ConvertFrom-Json

if ($null -ne $EXISTING_ENV -and $null -ne $EXISTING_ENV.id) {
    Write-Host "Found existing environment: $($EXISTING_ENV.name) in $($EXISTING_ENV.resourceGroup). Reusing it." -ForegroundColor Yellow
    $ENV_ID = $EXISTING_ENV.id
} else {
    Write-Host "Creating new Container Apps Environment: $CONTAINERAPPS_ENV..."
    $ENV_ID = (az containerapp env create `
      -n "$CONTAINERAPPS_ENV" `
      -g "$RESOURCE_GROUP" `
      -l "$LOCATION" `
      --logs-workspace-id "$LAW_ID" `
      --logs-workspace-key "$LAW_KEY" --query id -o tsv).Trim()
}

# ============================================================
# 6. DEPLOY CONTAINER APP
# ============================================================
Write-Host "Deploying Container App: $CONTAINER_APP_NAME..."
az containerapp create `
  -n "$CONTAINER_APP_NAME" `
  -g "$RESOURCE_GROUP" `
  --environment "$ENV_ID" `
  --image "$FULL_IMAGE_NAME" `
  --ingress external `
  --target-port "$TARGET_PORT" `
  --registry-server "$ACR_LOGIN_SERVER" `
  --registry-username "$ACR_USER" `
  --registry-password "$ACR_PASS" `
  --min-replicas 1 `
  --max-replicas 1 --only-show-errors

# ============================================================
# 7. DONE
# ============================================================
$APP_URL = (az containerapp show -n "$CONTAINER_APP_NAME" -g "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv).Trim()

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "DEPLOYMENT SUCCESSFUL" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host "URL: https://$APP_URL"
Write-Host "Health: https://$APP_URL/health"
Write-Host "Docs: https://$APP_URL/docs"
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "To delete all resources:"
Write-Host "az group delete --name $RESOURCE_GROUP --yes --no-wait"
Write-Host "=========================================="
