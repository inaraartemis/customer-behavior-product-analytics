import pandas as pd
import datetime as dt
import matplotlib.pyplot as plt
import seaborn as sns

def load_and_clean_data(filepath):
    """Loads data and performs initial cleaning."""
    print("Loading data...")
    # Using ISO-8859-1 as this dataset often contains such encoding
    df = pd.read_csv(filepath, encoding='ISO-8859-1')
    
    print(f"Initial shape: {df.shape}")
    
    # Drop rows without CustomerID
    df.dropna(subset=['CustomerID'], inplace=True)
    
    # Remove cancelled transactions for sales analysis (optional based on goal)
    # We keep a copy of returns for return rate analysis later if needed
    df_clean = df[~df['InvoiceNo'].str.contains('C', na=False)].copy()
    
    # Calculate Total Amount
    df_clean['TotalAmount'] = df_clean['Quantity'] * df_clean['UnitPrice']
    
    # Parse dates
    df_clean['InvoiceDate'] = pd.to_datetime(df_clean['InvoiceDate'])
    
    print(f"Cleaned shape: {df_clean.shape}")
    return df_clean

def perform_cohort_analysis(df):
    """Calculates retention rates matrix."""
    print("\n--- Cohort Analysis ---")
    
    # Get Acquisition Month
    df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M')
    df['CohortMonth'] = df.groupby('CustomerID')['InvoiceDate'].transform('min').dt.to_period('M')
    
    # Calculate Cohort Index
    def get_month_int(dcol):
        return dcol.dt.year * 12 + dcol.dt.month

    df['CohortIndex'] = get_month_int(df['InvoiceMonth']) - get_month_int(df['CohortMonth']) + 1
    
    # Pivot
    cohort_counts = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().unstack()
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0)
    
    print(retention.head())
    return retention

def perform_rfm_analysis(df):
    """Segments customers based on Recency, Frequency, Monetary value."""
    print("\n--- RFM Analysis ---")
    snapshot_date = df['InvoiceDate'].max() + dt.timedelta(days=1)
    
    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
        'InvoiceNo': 'nunique',
        'TotalAmount': 'sum'
    }).rename(columns={'InvoiceDate': 'Recency', 'InvoiceNo': 'Frequency', 'TotalAmount': 'Monetary'})
    
    # Scoring
    r_labels = range(4, 0, -1)
    f_labels = range(1, 5)
    m_labels = range(1, 5)
    
    rfm['R'] = pd.qcut(rfm['Recency'], q=4, labels=r_labels).astype(int)
    rfm['F'] = pd.qcut(rfm['Frequency'].rank(method='first'), q=4, labels=f_labels).astype(int)
    rfm['M'] = pd.qcut(rfm['Monetary'], q=4, labels=m_labels).astype(int)
    
    rfm['RFM_Score'] = rfm['R'] + rfm['F'] + rfm['M']
    
    def segment(row):
        if row['RFM_Score'] >= 9: return 'Champions'
        elif row['RFM_Score'] >= 5: return 'Loyal'
        else: return 'At Risk'
        
    rfm['Segment'] = rfm.apply(segment, axis=1)
    
    print(rfm['Segment'].value_counts())
    return rfm

if __name__ == "__main__":
    # Ensure this matches your file path
    FILE_PATH = 'd:\\personal\\Projects\\Customer-Lifestyle\\data\\OnlineRetail.csv'
    
    try:
        df = load_and_clean_data(FILE_PATH)
        retention_matrix = perform_cohort_analysis(df)
        rfm_segments = perform_rfm_analysis(df)
        
        # Save data for Streamlit app
        import os
        DATA_DIR = os.path.dirname(FILE_PATH)
        os.makedirs(DATA_DIR, exist_ok=True)
        
        cleaned_path = os.path.join(DATA_DIR, 'cleaned_data.csv')
        rfm_path = os.path.join(DATA_DIR, 'rfm_data.csv')
        
        df.to_csv(cleaned_path, index=False)
        rfm_segments.to_csv(rfm_path)
        
        print(f"\nData saved to:\n- {cleaned_path}\n- {rfm_path}")
        print("\nAnalysis Complete. You can now run the Streamlit app.")
    except FileNotFoundError:
        print(f"Error: File not found at {FILE_PATH}. Please check the path.")
    except Exception as e:
        print(f"An error occurred: {e}")
