import pandas as pd
import numpy as np
import datetime as dt

def get_cohort_matrix(df):
    """Calculates the cohort retention matrix"""
    def get_month(x):
        return dt.datetime(x.year, x.month, 1)

    df = df.copy()
    df['InvoiceMonth'] = df['InvoiceDate'].apply(get_month)
    grouping = df.groupby('CustomerID')['InvoiceMonth']
    df['CohortMonth'] = grouping.transform('min')

    def get_date_int(df, column):
        year = df[column].dt.year
        month = df[column].dt.month
        return year, month

    invoice_year, invoice_month = get_date_int(df, 'InvoiceMonth')
    cohort_year, cohort_month = get_date_int(df, 'CohortMonth')
    years_diff = invoice_year - cohort_year
    months_diff = invoice_month - cohort_month
    df['CohortIndex'] = years_diff * 12 + months_diff + 1

    grouping = df.groupby(['CohortMonth', 'CohortIndex'])
    cohort_data = grouping['CustomerID'].apply(pd.Series.nunique)
    cohort_data = cohort_data.reset_index()
    cohort_counts = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='CustomerID')
    cohort_sizes = cohort_counts.iloc[:,0]
    retention = cohort_counts.divide(cohort_sizes, axis=0)
    retention.index = retention.index.strftime('%Y-%m')
    return retention

def calculate_rfm(df):
    """Calculates RFM metrics and segments"""
    snapshot_date = df['InvoiceDate'].max() + dt.timedelta(days=1)
    rfm = df.groupby('CustomerID').agg({
        'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
        'InvoiceNo': 'nunique',
        'TotalAmount': 'sum'
    })
    rfm.rename(columns={'InvoiceDate': 'Recency',
                        'InvoiceNo': 'Frequency',
                        'TotalAmount': 'Monetary'}, inplace=True)
    
    r_labels = range(4, 0, -1)
    f_labels = range(1, 5)
    m_labels = range(1, 5)
    r_quartiles = pd.qcut(rfm['Recency'], q=4, labels=r_labels, duplicates='drop') # drop duplicates to handle edge cases
    # Use rank first for frequency as it often has many ties
    f_quartiles = pd.qcut(rfm['Frequency'].rank(method='first'), q=4, labels=f_labels)
    m_quartiles = pd.qcut(rfm['Monetary'], q=4, labels=m_labels)

    rfm = rfm.assign(R=r_quartiles.values, F=f_quartiles.values, M=m_quartiles.values)
    rfm['RFM_Score'] = rfm[['R','F','M']].sum(axis=1)
    
    def segment_label(df):
        if df['RFM_Score'] >= 9: return 'Gold'
        elif 5 <= df['RFM_Score'] < 9: return 'Silver'
        else: return 'Bronze'

    rfm['Segment'] = rfm.apply(segment_label, axis=1)
    return rfm

def get_monthly_revenue(df):
    """Calculates monthly revenue"""
    df = df.copy()
    df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M')
    return df.groupby('InvoiceMonth')['TotalAmount'].sum()

def get_product_performance(df):
    """Calculates top products by revenue"""
    return df.groupby('Description')['TotalAmount'].sum().sort_values(ascending=False).head(10)
