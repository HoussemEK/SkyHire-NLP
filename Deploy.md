# **Generic End-to-End MLOps Workflow (Azure)**

---

## **1) Goal & Architecture**

**Objective:**
Train a model, expose it as an API, containerize it, and deploy it automatically on Azure.

**Target architecture:**

```
Local Code
→ GitHub Repository
→ CI/CD (GitHub Actions)
→ Docker Image
→ Azure Container Registry
→ Azure Container Apps
→ Public ML API
```

---

## **2) Environment Setup**

### **2.1 Required Tools**

Install:

* Python (3.9+)
* Git
* Docker Desktop
* Azure CLI
* Code editor (VS Code recommended)

### **2.2 Verify Installation**

```bash
python --version
git --version
docker --version
az --version
```

### **2.3 Initial Configuration**

```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

az login
az account show
az account set --subscription "Your Subscription"
```

---

## **3) Project Initialization**

### **3.1 Create Project Structure**

```
project-root/
│
├── data/
├── model/
├── app/
├── tests/
├── scripts/
├── requirements.txt
└── Dockerfile
```

### **3.2 Virtual Environment**

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### **3.3 Install Dependencies**

Typical dependencies:

* numpy, pandas
* scikit-learn / torch / tensorflow
* mlflow (optional but recommended)
* fastapi
* uvicorn
* pytest

```bash
pip install -r requirements.txt
```

---

## **4) Model Training & Packaging**

### **4.1 Data Preparation**

* Load or generate dataset
* Clean and preprocess data
* Split into train / validation / test

### **4.2 Train Model**

Create a training script that:

* Trains the model
* Evaluates it
* Saves the trained model artifact

### **4.3 Save Model Artifact**

* Save locally (`.pkl`, `.pt`, `.onnx`, etc.)
* Version the model file or directory

### **Checkpoint**

* Model can be loaded independently
* Training is reproducible

---

## **5) Build a Prediction API**

### **5.1 API Structure**

```
app/
├── main.py
├── schemas.py
├── model_loader.py
└── utils.py
```

### **5.2 API Responsibilities**

* Load trained model at startup
* Validate input data
* Run inference
* Return predictions
* Expose `/health` endpoint

### **5.3 Run Locally**

```bash
uvicorn app.main:app --reload --port 8000
```

### **5.4 Validate**

* Test endpoints manually or via scripts
* Check FastAPI docs at `/docs`

---

## **6) Containerization with Docker**

### **6.1 Dockerfile**

Dockerfile should:

* Use a Python base image
* Install dependencies
* Copy model and API code
* Start the API server

### **6.2 `.dockerignore`**

Exclude:

```
venv/
__pycache__/
.git/
*.pyc
```

### **6.3 Build & Run**


### **Checkpoint**

* API works fully inside the container

---

## **7) Deploy to Azure**

### **7.1 Create Azure Resources**

* Resource Group
* Azure Container Registry (ACR)
* Azure Container App Environment
* Azure Container App

### **7.2 Push Image to ACR**

```bash
docker tag ml-api <acr-name>.azurecr.io/ml-api
docker push <acr-name>.azurecr.io/ml-api
```

### **7.3 Deploy Container App**

* Select container image from ACR
* Expose HTTP endpoint
* Configure CPU and memory
* Enable autoscaling (optional)

### **7.4 Validate Deployment**

* Access public URL
* Call prediction endpoint
* Confirm correct responses

---

## **8) CI/CD with GitHub Actions**

### **8.1 Initialize Git**

```bash
git init
git add .
git commit -m "Initial commit"
```

### **8.2 Create GitHub Repository**

Push your local repository to GitHub.

### **8.3 Configure Secrets**

Add secrets:

* Azure credentials
* ACR credentials
* Resource names

### **8.4 CI/CD Pipeline Responsibilities**

On each push:

1. Run tests
2. Build Docker image
3. Push image to ACR
4. Deploy to Azure Container Apps

### **8.5 Trigger & Observe**

* Push to main branch
* Check GitHub Actions logs

---

## **10) Cleanup (Cost Control)**

Delete:

* Azure Container App
* Container Registry
* Resource Group

---

## **11) Final Outcome**

You end up with:

* A reusable ML project structure
* A production-ready inference API
* Dockerized deployment
* Automated CI/CD on Azure

