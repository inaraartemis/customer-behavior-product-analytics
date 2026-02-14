# How to Run

## Prerequisites
- Python 3.8+
- pip (Python package installer)

## Installation

1.  **Clone the repository** (if applicable) or navigate to the project folder.
2.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```
3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### 1. Run Analysis Notebooks
Navigate to the `analysis/` folder and launch Jupyter Notebook:
```bash
jupyter notebook
```
Run the notebooks in the following order:
1.  `data_cleaning.ipynb` (Critical: generates `cleaned_data.csv`)
2.  `cohort_analysis.ipynb`
3.  `rfm_segmentation.ipynb` (Critical: generates `rfm_data.csv`)
4.  `product_analysis.ipynb`

### 2. Launch Streamlit Dashboard
From the root directory, run:
```bash
streamlit run streamlit_app/app.py
```
The app will open in your default browser at `http://localhost:8501`.

## Troubleshooting
- **Data Not Found**: Ensure `OnlineRetail.csv` is in the `data/` folder.
- **Missing Columns**: Run `data_cleaning.ipynb` to regenerate the processed datasets.
