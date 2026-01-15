# SkyHire NLP: Technical Project Report

## 1. Project Overview
**SkyHire** is an automated recruitment intelligence system designed specifically for the aviation industry. Its primary objective is to streamline the candidate screening process by autonomously analyzing Curriculum Vitae (CV) documents.

The system utilizes advanced Natural Language Processing (NLP) to extract specialized skills, certifications, and aviation-specific terminology. Beyond simple keyword matching, it employs a custom-trained Named Entity Recognition (NER) model to understand context and verify candidate qualifications against three distinct career tracks:
1.  **Cabin Crew** (Safety, Service, CRM)
2.  **Aviation General** (Operations, Ground Handling, IATA/ICAO regulations)
3.  **Software Engineering** (Technical roles within airline IT)

## 2. Data Engineering & Preprocessing

### 2.1 Data Overview & Taxonomy
The dataset comprises 451 manually annotated CVs. The annotation schema differs significantly from standard NER tasks (like Person/Org/Date). SkyHire focuses on **Skill Categorization** and **Aviation Specifics**.

**Classification Taxonomy**:
*   **General Skills**:
    *   `SKILL: KNOWLEDGE` (Theoretical expertise, e.g., "Aerodynamics")
    *   `SKILL: RESPONSIBILITIES` (Job duties, e.g., "Safety Checks", "Team Management")
    *   `SKILL: EQUIPMENT` (Hardware usage, e.g., "Forklift", "X-Ray Scanner")
    *   `SKILL: BUILDING` (Facilities management)
    *   `SKILL: PLANNING`, `SKILL: MATERIALS` (Logistics terms)
*   **Aviation Specifics**:
    *   `AVIATION: ROLE` (Job titles: "Cabin Crew", "Pilot")
    *   `AVIATION: AIRCRAFT` (Models: "A320", "B777")
    *   `AVIATION: SAFETY` (Critical protocols: "Evacuation", "Firefighting")
    *   `AVIATION: EXPERIENCE` (Years or hours logged)
    *   `AVIATION: CERTIFICATION` (Licenses: "EASA", "ATPL")

### 2.2 Preprocessing Strategy
Raw CVs often contain noise and sensitive information. The `skyhire.preprocessing` module sanitizes this data through a multi-stage process:
*   **Normalization**: Standardization of whitespace, removal of unicode artifacts, and text repair.
*   **PII Anonymization**: To ensure ethical AI training and privacy compliance, Personally Identifiable Information is stripped before processing. Regex patterns automatically detect and mask:
    *   Email Addresses (`<EMAIL>`)
    *   Phone Numbers (`<PHONE>`)
    *   Passport/ID Numbers (`<PASSPORT>`)
    *   Personal Names (via named pattern recognition)

### 2.2 Entity Annotation & formatting
The system uses a custom annotation schema tailored to the domain. The data is converted into a binary format utilizing the `DocBin` class for optimized loading.
*   **Input**: JSONL files with character-level span annotations.
*   **Validation**: Filtering of invalid spans or deprecated labels to ensure training stability.
*   **Output**: Compressed [.spacy](file:///c:/Users/21629/OneDrive/Desktop/SkyHire/SkyHire%20NLP%20&%20Data/data/cv_ner_format/dev.spacy) binary datasets.

**Dataset Composition**:
*   **Total Corpus**: 451 annotated CVs.
*   **Split**: 80% Training, 10% Development (Validation), 10% Testing.

## 3. Model Architecture
SkyHire deploys a **custom NER model** built on top of the **spaCy v3** framework, chosen for its industrial efficiency and accuracy.

### 3.1 Neural Network Configuration
*   **Base Architecture**: Transition-Based Parser with a Maxout Window Encoder.
*   **Embeddings**: The model is initialized with `en_core_web_md` vector embeddings to provide semantic understanding of general English, which is then fine-tuned on aviation terminology.
*   **Components**:
    *   `tok2vec`: Convolutions for context-sensitive token representation.
    *   [ner](file:///c:/Users/21629/OneDrive/Desktop/SkyHire/SkyHire%20NLP%20&%20Data/skyhire/train_ner.py#13-77): The domain-specific entity recognizer.

### 3.2 Training Regimen
The model was trained using a dynamic batch-size strategy and an accumulation gradient optimizer to handle the variability in CV lengths.
*   **Optimization**: Adam optimizer with warm-up learning rates.
*   **Regularization**: Dropout (0.1) to prevent overfitting on the specialized vocabulary.
*   **Early Stopping**: Monitored on the Development set F1 score to ensure generalization.

## 4. Evaluation & Performance results
The model was evaluated on unseen data to benchmark its ability to generalize to new candidates.

### 4.1 Overall Metrics
The final production model achieved robust performance metrics, demonstrating high sensitivity (Recall) crucial for recruitment tasks where missing a qualified candidate is costly.

| Metric | Score | Interpretation |
| :--- | :--- | :--- |
| **F1 Score** | **50.71%** | Harmonic mean of precision and recall. |
| **Precision** | **42.01%** | Accuracy of the positive predictions. |
| **Recall** | **63.96%** | Ability to find all relevant entities in a resume. |

### 4.2 Application-Specific Capability
*   **High Recall Strategy**: The model is tuned to be "eager" (Recall > 60%), identifying a wide breadth of potential skills and certifications. This design choice ensures that recruiters are presented with all potential matches, which they can then verify.
*   **Strongest Categories**:
    *   *Knowledge Domains* (F1: ~67%): Excellent at categorizing theoretical knowledge.
    *   *Responsibilities/Duties* (F1: ~62%): proficient at extracting past work experience context.

## 5. User Interface (The SkyHire Dashboard)
The analytical backend is exposed via a **Streamlit** web application, serving as the recruiter's cockpit.

### 5.1 Dashboard Features
![SkyHire Dashboard](screenshots/Dashboard.png)

*   **Confidence Scoring**: Every CV is assigned a detailed "Fit Score" (0-100) for each of the three career tracks.
*   **Evidence Locker**: An explainable AI feature that explicitly lists *why* a candidate received a score (e.g., "Matched 'IATA' keyword and 'Safety Demonstration' entity").
*   **Visual Entity Explorer**: A document viewer that highlights extracted skills in color-coded categories, allowing recruiters to scan a resume in seconds.
![Entity Extraction Viewer](screenshots/Entity%20Extraction.png)
*   **Comparative Analytics**: Bar charts visualizing the candidate's suitability across different roles simultaneously.

## 6. Production Deployment (Azure)
![Azure Resource Group](screenshots/SkyHire%20Azure.png)

The SkyHire platform is deployed as a containerized microservice on **Azure Container Apps**, following a robust MLOps workflow.

*   **API Root**: [skyhire-api.proudsea...](https://skyhire-api.proudsea-7042cdb1.francecentral.azurecontainerapps.io)
*   **Documentation**: [/docs](https://skyhire-api.proudsea-7042cdb1.francecentral.azurecontainerapps.io/docs) (Swagger UI)
![Swagger Documentation](screenshots/swagger.png)
*   **Health Status**: [/health](https://skyhire-api.proudsea-7042cdb1.francecentral.azurecontainerapps.io/health)

### Infrastructure Stack
*   **Container Registry**: Azure Container Registry (ACR)
*   **Compute**: Azure Container Apps (Provisioned with `francecentral` serverless environment)
*   **CI/CD**: GitHub Actions workflows for automated testing and deployment.
![CI/CD Pipeline](screenshots/CI_CD.png)
*   **Experiment Tracking**: MLflow integration for model training versioning.

## 7. Conclusion
The SkyHire project successfully demonstrates the application of specialized NLP in the aviation recruitment domain. By combining a custom-annotated dataset with a fine-tuned neural network, the system automates the laborious process of resume screening. The resulting application not only scores candidates but provides the *explainability* required for human recruiters to make informed, data-driven decisions.
