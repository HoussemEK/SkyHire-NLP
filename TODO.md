# SkyHire Project Roadmap ✈️

This document tracks the progress and deployment strategy for the SkyHire NLP & Scoring system.

---

## 🧹 Phase 0: Workspace Cleanup & Refactoring
*Goal: Transition from a "Lab" project to a clean "Production" repository.*

### 0.1 Granular Audit Table

| Item | Status | Action | Rationale |
| :--- | :--- | :--- | :--- |
| `skyhire/` | **Keep** | None | Core package for all logic (`preprocess`, `train`, `eval`). |
| `cv_scoring_api/` | **Keep** | Rename to `backend/` | Future-proof naming for deployment. |
| `streamlit_app.py` | **Keep** | Rename to `app.py` | Standard streamlit naming convention. |
| `Project_Final_Report.md`| **Keep** | None | Primary project documentation. |
| `Model Dev/` | **Keep** | Rename to `research/` | Valuable history, but not "production" code. |
| `Job Web Scraping/` | **Keep** | Move to `research/scraping/`| Keep scrapers and sample data for JD analysis. |
| `data/` | **Keep** | Reorganize | Root data folder is essential. |
| `models/spacy_ner/model-best`| **Keep** | Move to `assets/models/`| Primary production asset. |
| `scripts/` | **Delete** | Verify & Remove | Code already migrated to `skyhire/`. |
| `evaluation_report.md`| **Delete** | Remove | Superseded by `Project_Final_Report.md`. |
| `CV1_analyzed (1).json`| **Delete** | Remove | Temporary debug outputs. |
| `train_cmd.txt` | **Delete** | Remove | Documented in `skyhire/train_ner.py`. |
| `test_cv_*.json` | **Move** | Move to `data/samples/`| Keep for app testing but out of root. |
| `skyhire.egg-info/` | **Delete** | Remove | Transient build data. |

### 0.2 Implementation Steps
- [x] **Step 1: The Research Archive**: Create a `research/` directory and move `Model Dev` and `Job Web Scraping` inside it.
- [x] **Step 2: Asset Consolidation**: Create `assets/models/` and move `model-best` there.
- [x] **Step 3: Data Hygiene**: Move all `test_cv_*.json` to `data/samples/`.
- [x] **Step 4: API Refactor**:
    - [x] Rename `cv_scoring_api` to `backend`.
    - [x] Update imports in `backend/app/scoring.py` to point to the new project paths.
- [x] **Step 5: Final Purge**: Delete the files marked as 🔴 Delete above once Step 4 is verified.

---

## ✅ Phase 1: Environment & Restructuring
- [x] Establish package structure (`skyhire/`).
- [x] Refactor preprocessing and conversion modules.
- [x] Set up modular scoring API (`cv_scoring_api`).
- [x] Verify data pipeline integrity.

---

## ✅ Phase 2: Model Engineering & Optimization
- [x] **Data Alignment Fix**: Resolved character offset shifts for NER training.
- [x] **NER Training**: Optimized spaCy model (F1: 50.7%, Recall: 64%).
- [x] **Evaluation**: Benchmarked against baseline with full metric breakdown.

---

## ✅ Phase 3: Application & User Experience
- [x] **Streamlit App**: Built interactive dashboard for candidate analysis.
- [x] **UI Overhaul**: Implemented high-contrast theme and mobile-friendly layouts.
- [x] **Evidence Locker**: Developed explainable AI component for scoring transparency.

---

## ✅ Phase 4: Final Reporting
- [x] **Technical Whitepaper**: Compiled comprehensive `Project_Final_Report.md`.
- [x] **Documentation**: Usage instructions and model architecture details.

---

## 🚀 Phase 5: Deployment & MLOps (Azure)
*Goal: Containerize the backend API and deploy with full CI/CD following the Azure MLOps workflow.*

### 5.1 Environment & Tooling Setup
- add a requirements.txt file to the root directory
- [x] **Tooling Check**: Verified `docker`, `az cli`, and `git` are ready.
- [x] **Azure Login**: Authenticated via `az login` (Azure for Students).
- [x] **MLflow Setup**: Integrated custom MLflow logger into `train_ner.py`.

### 5.2 API & Containerization
- [x] **Inference API**: Refined `backend/app/spacy_loader.py` for container parity.
- [x] **Dockerfile**: Created production-ready Dockerfile.
- [x] **Dockerignore**: Optimized build context.
- [x] **Local Validation**: Build and run successful. Container verified at http://localhost:8000/health.

### 5.3 Azure Infrastructure (Manual/Scripted)
- [x] **Deployment Script**: Created `deploy_azure.ps1` (hardened for quota reuse).
- [x] **Resource Group**: Provisioned (`rg-skyhire-prod-kvi4`).
- [x] **ACR Setup**: Provisioned (`skyhireacr21629kvi4`).
- [x] **Container App Environment**: Provisioned (`skyhire-env`).
- [x] **Application Deployment**: Live on Azure Container Apps.

### 5.4 CI/CD Automation (GitHub Actions)
- [x] **Git Ignore**: Added comprehensive `.gitignore`.
- [/] **Git Init**: Initialize the repository and push to GitHub (User action).
- [ ] **Secrets Configuration**: Add Azure/ACR credentials to GitHub Secrets.
- [x] **CI Pipeline**: Created `.github/workflows/ci.yml` for automated testing.
- [x] **CD Pipeline**: Created `.github/workflows/cd.yml` for automated deployment to Azure.

### 5.5 Final Handover & Cleanup
- [ ] **Public Endpoint Test**: Verify the public API URL with a test CV.
- [ ] **Streamlit Deployment**: (Optional) Host the Streamlit frontend on Azure App Service or Streamlit Cloud.
- [ ] **Documentation**: Update the final report with deployment endpoints.
- [ ] **Resource Cleanup**: Script the deletion of resources for cost control if needed.
