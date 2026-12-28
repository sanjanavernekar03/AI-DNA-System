# 🧬 AI-Powered DNA Sequence Classification & Prediction System

### An Intelligent Bioinformatics and Healthcare Support Platform

\<p align="center">
&#x20; \<strong>YOUR DNA. YOUR INSIGHT.\</strong>
&#x20; \<br/>
&#x20; Transforming genomic sequences into meaningful insights through bioinformatics and machine learning.
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge\&logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Flask-Backend-black?style=for-the-badge&logo=flask](https://img.shields.io/badge/Flask-Backend-black?style=for-the-badge\&logo=flask)" />
&#x20; \<img src="[https://img.shields.io/badge/MySQL-Database-4479A1?style=for-the-badge&logo=mysql&logoColor=white](https://img.shields.io/badge/MySQL-Database-4479A1?style=for-the-badge\&logo=mysql\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange?style=for-the-badge&logo=scikitlearn&logoColor=white](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange?style=for-the-badge\&logo=scikitlearn\&logoColor=white)" />
\</p>

\<p align="center">
&#x20; \<a href="[https://github.com/sanjanavernekar03/AI-DNA-System](https://github.com/sanjanavernekar03/AI-DNA-System)">
&#x20;   \<img src="[https://img.shields.io/badge/GitHub-View%20Repository-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-View%20Repository-181717?style=for-the-badge\&logo=github)" />
&#x20; \</a>
\</p>

---

## 📌 Table of Contents

- [About the Project](#-about-the-project)
- [Key Features](#-key-features)
- [Genomic Classification](#-genomic-classification)
- [System Workflow](#-system-workflow)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Running the Application](#-running-the-application)
- [Administrator Dashboard](#-administrator-dashboard)
- [Multilingual Interaction](#-multilingual-interaction)
- [Future Enhancements](#-future-enhancements)
- [Disclaimer](#-disclaimer)
- [Author](#-author)

---

## 🧬 About the Project

The **AI-Powered DNA Sequence Classification & Prediction System** is a bioinformatics and healthcare-oriented web application designed for DNA sequence analysis, genomic classification, and disease-risk prediction.

The system processes DNA sequences containing four nucleotide bases:

| Base | Name     |
| :--: | -------- |
|   A  | Adenine  |
|   T  | Thymine  |
|   G  | Guanine  |
|   C  | Cytosine |

By combining bioinformatics techniques, genomic feature extraction, and machine-learning models, the application analyses DNA sequences and presents classification and prediction results through an integrated web interface.

In addition to genomic analysis, the platform incorporates healthcare support features such as an AI chatbot, hospital recommendations, doctor search, appointment booking, health guidance, report generation, multilingual interaction, and administrative management.

The goal is to bring genomic analysis and healthcare-oriented assistance together in one platform.

## ✨ Key Features

\<table>
\<tr>
\<td width="50%">

### 🔬 DNA Sequence Analysis

- DNA sequence input and processing
- GC and AT content calculation
- Sequence similarity analysis
- Sequence alignment
- Mutation-related analysis
- Identification of CDS, promoters, and introns

\</td>
\<td width="50%">

### 🤖 Genomic Classification

- Trinucleotide k-mer feature extraction
- 64-dimensional feature representation
- Random Forest classification
- Gradient Boosting prediction
- Genomic risk classification
- Trained machine-learning models

\</td>
\</tr>
\<tr>
\<td width="50%">

### 📊 Reports & Visualization

- Analysis result presentation
- Classification and prediction records
- PDF report generation
- Data visualization
- Mutation and similarity reports
- Analysis history

\</td>
\<td width="50%">

### 🏥 Healthcare Support

- Hospital information and recommendations
- Doctor search and availability
- Doctor appointment booking
- AI chatbot-based healthcare assistance
- Health guidance
- High-risk case monitoring

\</td>
\</tr>
\<tr>
\<td width="50%">

### 💬 Interactive Experience

- Multilingual interaction
- Chatbot-based assistance
- Website feature navigation
- Interactive user interface
- Voice-based interaction support

\</td>
\<td width="50%">

### ⚙️ Administration

- Dedicated administrator access
- Dashboard analytics
- User management
- DNA upload and prediction monitoring
- High-risk case monitoring
- Audit logs and reports

\</td>
\</tr>
\</table>

## 🧪 Genomic Classification

The system supports the following classification categories:

| No. | Classification       |
| :-: | -------------------- |
|  01 | Cancer               |
|  02 | Cystic Fibrosis      |
|  03 | Healthy              |
|  04 | Huntington's Disease |
|  05 | Sickle Cell Disease  |

### Machine-Learning Models

**1. Random Forest**

- Uses genomic features extracted through trinucleotide k-mer analysis.
- Uses a 64-dimensional feature representation.
- Supports DNA sequence classification.

**2. Gradient Boosting**

- Supports genomic risk prediction through the project's trained model.
- Uses extracted genomic features for prediction.

**Model identifiers:**

- `RandomForestClassifier_kmer`
- `GenomicRiskGradientBoosting`

## 🔄 System Workflow

The following diagram illustrates the overall DNA sequence analysis and prediction workflow.

```mermaid
flowchart TD
    A([Start]) --> B[DNA Sequence Input]
    B --> C[Sequence Validation]
    C --> D[DNA Sequence Analysis]

    D --> E[GC and AT Content]
    D --> F[Sequence Alignment and Similarity]
    D --> G[Genomic Region Analysis]

    E --> H[Feature Extraction]
    F --> H
    G --> H

    H --> I[Trinucleotide k-mer Features]
    I --> J[Machine Learning Models]

    J --> K[Classification and Prediction]
    K --> L[Results and Reports]
    L --> M([End])
```

## 🛠️ Technology Stack

| Layer                     | Technologies            |
| ------------------------- | ----------------------- |
| Programming Language      | Python 3.12.10          |
| Backend Framework         | Flask                   |
| Frontend                  | HTML5, CSS3, JavaScript |
| Database                  | MySQL                   |
| Database Connector        | MySQL Connector/Python  |
| Machine Learning          | Scikit-learn            |
| Data Processing           | Pandas, NumPy           |
| Scientific Computing      | SciPy                   |
| Bioinformatics            | Biopython               |
| Model Management          | Joblib                  |
| Report Generation         | ReportLab               |
| Visualization             | Matplotlib              |
| Environment Configuration | Python-dotenv           |
| Testing                   | Pytest                  |
| Version Control           | Git, GitHub             |

## 📁 Project Structure

```text
AI-DNA-System/
│
├── app/
│   ├── agents/
│   ├── database/
│   ├── ml/
│   │   └── models/
│   ├── rag/
│   ├── reports/
│   ├── routes/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   ├── images/
│   │   └── js/
│   ├── templates/
│   └── tools/
│
├── dataset/
│   ├── disease_prediction/
│   │   ├── processed/
│   │   └── raw/
│   ├── hospital_knowledge/
│   └── dna_classification_dataset.csv
│
├── ml/
│   └── disease/
│
├── models/
│
├── scripts/
│
├── tests/
│
├── generate_documentation_pdf.py
├── pytest.ini
├── requirements.txt
├── schema.sql
├── run.py
├── .env.example
├── .gitignore
└── README.md
```

*The directory structure highlights the major components of the application. Additional modules, trained models, datasets, scripts, and test files are included in the repository.*

## 💻 Installation and Setup

### Prerequisites

Make sure the following software is installed:

- Python 3.12.10
- MySQL Server
- Git
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/sanjanavernekar03/AI-DNA-System.git
```

### 2. Open the Project Directory

```bash
cd AI-DNA-System
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**

```cmd
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Configure your database settings:

```env
SECRET_KEY=your-secret-key
FLASK_APP=run.py
FLASK_DEBUG=1
PORT=5000

DB_HOST=localhost
DB_PORT=3306
DB_NAME=ai_dna_merged_project
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
```

Configure the other required application settings and API keys using the placeholders provided in `.env.example`.

**Important:** Replace example values with your own credentials. Never upload your actual `.env` file or private API keys to GitHub.

Ensure that MySQL Server is running before starting the application.

Refer to the application's database configuration and `schema.sql` for database initialization requirements.

## 🚀 Running the Application

After completing the installation and configuration steps, start the application:

```bash
python run.py
```

Open the application in your browser:

| Application         | URL                                                        |
| ------------------- | ---------------------------------------------------------- |
| Main Application    | [http://127.0.0.1:5000/](http://127.0.0.1:5000/)           |
| Administrator Panel | [http://127.0.0.1:5000/admin](http://127.0.0.1:5000/admin) |

The application provides access to DNA analysis, classification, prediction, healthcare support, reports, and other integrated modules.

## ⚙️ Administrator Dashboard

The administrator dashboard provides centralized application management.

**Available capabilities include:**

- Dashboard statistics and analytics
- User search and management
- Account activation and deactivation
- Role management
- DNA upload monitoring
- Classification and prediction monitoring
- High-risk case monitoring
- Report management
- Audit logs
- Dark, Light, and System themes

Administrator access requires valid application credentials. Never publish real passwords or default administrator credentials in the repository.

## 🌐 Multilingual Interaction

The application supports interaction in multiple languages:

- English
- Kannada
- Hindi
- Tamil
- Telugu

### Interactive Modules

| Module     | Purpose                                |
| ---------- | -------------------------------------- |
| DO IT      | Website actions and feature navigation |
| TALK TO ME | Chatbot-based interaction              |

These modules provide users with an interactive way to navigate and communicate with the application.

## 🔮 Future Enhancements

- Telehealth integration
- Home sample collection services
- Further improvements to genomic analysis
- Expanded healthcare support features
- Enhanced genomic prediction capabilities

## ⚠️ Disclaimer

This project is an academic bioinformatics and software development project.

The DNA classification and prediction outputs are intended for educational and research purposes only. They should not be treated as a clinical diagnosis or a substitute for professional medical advice, medical testing, or genetic counselling.

Healthcare information and recommendations provided through the application should be independently verified with qualified healthcare professionals.

## 👩‍💻 Author

\<p align="center">   \<strong>Sanjana Vernekar\</strong>   \<br/>   Computer Science and Engineering   \<br/>\<br/>   \<a href="[https://github.com/sanjanavernekar03](https://github.com/sanjanavernekar03)">     \<img src="[https://img.shields.io/badge/GitHub-sanjanavernekar03-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-sanjanavernekar03-181717?style=for-the-badge\&logo=github)" />   \</a> \</p>

---

\<p align="center">   \<strong>🧬 AI-Powered DNA Sequence Classification & Prediction System\</strong>   \<br/>   \<em>YOUR DNA. YOUR INSIGHT.\</em>   \<br/>\<br/>   Exploring Genomic Insights Through Technology. \</p>
