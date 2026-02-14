import pandas as pd
import streamlit as st
import datetime as dt
import config

@st.cache_data
def load_raw_data():
    """Validates if raw data exists"""
    try:
        df = pd.read_csv(config.DATA_PATH, encoding='ISO-8859-1', nrows=100) # Just peek to validate
        return True
    except FileNotFoundError:
        return False

@st.cache_data
def load_clean_data():
    """Loads cleaned data from CSV or processes raw data if needed"""
    try:
        df = pd.read_csv(config.CLEANED_DATA_PATH)
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        return df
    except FileNotFoundError:
        # If cleaned data doesn't exist, we might need to process raw data on the fly
        # For this portfolio, we assume the notebook has been run, or we can include simple cleaning logic here.
        # Let's include simple cleaning logic for robustness.
        try:
            df = pd.read_csv(config.DATA_PATH, encoding='ISO-8859-1')
            df.dropna(subset=['CustomerID'], inplace=True)
            df = df[~df['InvoiceNo'].astype(str).str.contains('C')]
            df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
            df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
            df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]
            df['CustomerID'] = df['CustomerID'].astype(int)
            return df
        except FileNotFoundError:
            st.error(f"Data not found at {config.DATA_PATH}. Please place the dataset there.")
            return pd.DataFrame()

@st.cache_data
def load_rfm_data():
    """Loads RFM data"""
    try:
        df = pd.read_csv(config.RFM_DATA_PATH)
        return df
    except FileNotFoundError:
        return pd.DataFrame()
