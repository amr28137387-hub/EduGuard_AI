# EduGuard AI
### Intelligent Academic Success and Early Warning System

Machine Learning Capstone Project | Badr University in Assiut  
Faculty of Artificial Intelligence and Data Management | Fall 2026–2027

**Team:** Amr Ahmed Abu El-Soud · Abdelgawad Atef  
**Teaching Assistant:** Ms. Walaa

## Overview
EduGuard AI studies university academic outcomes using information available at the end of semester one. It estimates later recorded grades, classifies resolved dropout versus graduation outcomes, and discovers academic profiles through unsupervised learning. It is an educational prototype for supportive academic advising, not a validated automated decision system.

## Dataset
The included dataset is **Predict Students' Dropout and Academic Success**, UCI dataset 697. It contains 4,424 records and 36 original features plus the outcome. The uploaded source file is semicolon-delimited. Inspection found no missing values or duplicate rows. The cleaned version normalizes column headings and uses comma delimiters; no records were removed.

| Original outcome | Count |
|---|---:|
| Graduate | 2,209 |
| Dropout | 1,421 |
| Enrolled | 794 |

Source: [UCI dataset 697](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success). Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict Students' Dropout and Academic Success* [Dataset]. DOI: [10.24432/C5MC89](https://doi.org/10.24432/C5MC89). Data license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Methodology
- Initial inspection, statistical summaries, outcome distribution, histograms, correlation matrix and boxplots.
- One-hot encoding of course and attendance mode; median numeric and most-frequent categorical imputation inside training pipelines. StandardScaler for regression, logistic regression and clustering; trees do not require scaling.
- End-of-semester-one predictors only; exclude semester-two features, final status, and demographic/financial attributes from supervised inputs.
- 80/20 supervised train/test splits (seed 42); classification split is stratified. Five-fold stratified cross-validation and grid search select classifier hyperparameters using training F1 only.
- Regression uses 3,554 records with positive recorded semester-two grades and approved units (2,843 train, 711 test). This is conditional grade estimation, not a prediction of whether a grade will exist.
- Binary classification uses 3,630 resolved outcomes (2,904 train, 726 test); Dropout=1, Graduate=0. Enrolled is excluded because its final outcome is unresolved.
- K-Means uses all 4,424 records and five first-semester academic measures without labels. Elbow and nearby silhouette comparisons select K; outcome labels are used only afterward to describe clusters.

## Actual experimental results
### Regression
| Model | MSE | RMSE | MAE | R² |
|---|---:|---:|---:|---:|
| Mean baseline | 1.8534 | 1.3614 | 1.0973 | -0.0005 |
| Linear Regression | 1.1251 | 1.0607 | 0.8337 | 0.3927 |

RMSE is in grade points on a 0–20 scale. R² is explained variance, not classification accuracy.

### Classification (positive class: dropout)
| Model | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Majority baseline | 60.88% | 0.00% | 0.00% | 0.00% |
| Logistic Regression | 84.85% | 78.62% | 84.15% | 81.29% |
| Decision Tree | 84.30% | 79.31% | 80.99% | 80.14% |

Logistic Regression was selected using training CV F1 (0.8153 vs 0.8023). On the test set it detected 239 of 284 dropouts; 45 were missed and 65 graduates were flagged incorrectly. The tree produced five fewer false alerts but missed nine more dropouts.

### Clustering
- Selected K: **4**; inertia: **7,521.0147**; full-data silhouette: **0.6116**.
- Cluster 1 has nearly zero mean semester-one approved units and the highest observed dropout fraction (79.51%). These historical fractions include unresolved students in the denominator and are not individual future probabilities.

![Combined model results](results/combined_models.png)

## Repository structure
```text
ML-Capstone-Project/
├── data/
│   ├── data.csv
│   └── cleaned_data.csv
├── notebooks/
│   └── EduGuard_AI.ipynb
├── models/                 # fitted pipelines and clustering bundle
├── results/                # PNG figures, CSV metrics/profiles, summary.json
├── generate_report.py      # PDF generation and Colab link update
├── requirements.txt
├── README.md
└── project_report.pdf
```

## Reproduce locally
The notebook was executed successfully using Python 3.13.5. In the repository root, create a virtual environment:

```bash
python -m venv .venv
```
Activate it: Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
jupyter notebook notebooks/EduGuard_AI.ipynb
```
Run all cells in order. The raw dataset is found automatically when running from the repository or notebooks directory. The notebook saves the cleaned dataset, figures, metrics and trained models. Only load trusted joblib artifacts, using the same package versions as training.

## Run in Google Colab
1. Open [Google Colab](https://colab.research.google.com/) and upload `notebooks/EduGuard_AI.ipynb`.
2. Save a copy to Drive. Run the cells from the beginning and upload the original `data/data.csv` (named `data.csv`) when prompted. The notebook exports artifacts to its project directory.
3. Set Share → General access → Anyone with the link → Viewer. Copy the direct notebook URL.
4. The PDF must contain that direct URL before submission. In the local repository, run:

```bash
python generate_report.py --colab-url "https://colab.research.google.com/drive/13mKEh0s5qnZ04rYNFAhCoaZ13Ue-USkB?usp=sharing"
```

The command above uses the team’s direct Colab share URL. The script regenerates the report from the exported results and embeds a clickable link. If using only Colab, upload `generate_report.py` into the project directory containing `results/`, then run it with the same argument in a code cell. A Colab homepage link is not sufficient.

## Report and submission
[Read the project report (PDF)](project_report.pdf). [Open the Google Colab notebook](https://colab.research.google.com/drive/13mKEh0s5qnZ04rYNFAhCoaZ13Ue-USkB?usp=sharing). The supplied PDF includes this direct notebook URL. Upload all repository files to a **public** repository named `ML-Capstone-Project`, check the Colab link from a private browser window, and submit the repository URL.

## Limitations and future work
This is a retrospective dataset from one institution; there is no chronological cohort identifier in the supplied file. Regression evaluates a selected cohort, and classification excludes unresolved outcomes. No claim of fairness, causal effect, or prospective performance is made. Consider nonlinear regression, gradient boosting, calibration, subgroup audits, chronological and external validation, and alternative clustering techniques. Use only for educational analysis and supportive human-reviewed outreach, not admissions, grading, or punitive decisions.
