import streamlit as st
import pandas as pd
import plotly.express as px
import os

from config import *
import data_loader
import analytics
import visuals

# Page Config
st.set_page_config(page_title="Customer & Product Lifestyle Dashboard", page_icon="🚀", layout="wide")

# Styling
st.markdown("""
<style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    h1, h2, h3 {
        font-family: 'Helvetica Neue', sans-serif;
        color: #333;
    }
    .metric-card {
        background-color: #f9f9f9;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Helper for KPI Card
def kpi_card(title, value, delta=None):
    st.metric(label=title, value=value, delta=delta)

def main():
    # Sidebar
    st.sidebar.title("Lifestyle Dashboard")
    
    # Navigation
    page = st.sidebar.radio("Go to", ["Executive Overview", "Customer Segmentation", "Product Performance", "Data Explorer", "Documentation"])
    
    st.sidebar.markdown("---")
    
    # Load Data
    with st.spinner("Loading Data..."):
        df = data_loader.load_clean_data()
        rfm = data_loader.load_rfm_data()

    if df.empty:
        st.error("Data not found. Please ensure data generation script has run.")
        st.stop()
        
    # Global Sidebar Filters
    st.sidebar.subheader("Filters")
    
    # Year Filter
    df['Year'] = df['InvoiceDate'].dt.year
    available_years = sorted(df['Year'].unique())
    
    selected_years = st.sidebar.multiselect("Select Year", available_years, default=available_years)
    
    if selected_years:
        df_filtered = df[df['Year'].isin(selected_years)]
    else:
        df_filtered = df # If nothing selected, show all (or could show none)

    # Main Content
    
    # --- EXECUTIVE OVERVIEW ---
    if page == "Executive Overview":
        st.title("Customer & Product Lifestyle Dashboard")
        st.markdown("Real-time pulse on revenue, customer activity, and product movement.")
        
        # KPIs
        col1, col2, col3, col4 = st.columns(4)
        
        total_revenue = df_filtered['TotalAmount'].sum()
        total_customers = df_filtered['CustomerID'].nunique()
        avg_order_value = df_filtered.groupby('InvoiceNo')['TotalAmount'].sum().mean()
        
        # Repeat rate calculation needs full history usually, but we'll approximate with filtered
        customer_counts = df_filtered['CustomerID'].value_counts()
        repeat_rate = (customer_counts > 1).mean() if not customer_counts.empty else 0

        with col1: kpi_card("Total Revenue", f"${total_revenue:,.0f}")
        with col2: kpi_card("Active Customers", f"{total_customers:,}")
        with col3: kpi_card("Avg Order Value", f"${avg_order_value:.2f}")
        with col4: kpi_card("Repeat Purchase Rate", f"{repeat_rate:.1%}")

        st.markdown("---")
        
        # Charts
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Revenue Trend")
            monthly_rev = analytics.get_monthly_revenue(df_filtered)
            monthly_rev.index = monthly_rev.index.astype(str)
            fig_trend = visuals.plot_revenue_trend(monthly_rev) # Use the visuals function
            st.plotly_chart(fig_trend, use_container_width=True)
            st.caption("Monthly revenue trajectory. Peaks indicate high-demand seasons to double down on.")
            
        with c2:
            st.subheader("Customer Segments")
            if not rfm.empty:
                # RFM is static/snapshot based, so filtering it by date might be misleading unless we re-run RFM. 
                # For this view, we'll show the latest snapshot but note it.
                st.caption("Based on latest RFM snapshot (independent of year filter)")
                fig_seg = visuals.plot_rfm_distribution(rfm)
                st.plotly_chart(fig_seg, use_container_width=True)
                st.caption("Distribution of your customer base. 'Gold' customers drive the most value; 'Bronze' need nurturing.")
            else:
                st.info("RFM data not available.")

    # --- CUSTOMER SEGMENTATION ---
    elif page == "Customer Segmentation":
        st.title("Customer Lifestyle Segmentation")
        
        tab1, tab2 = st.tabs(["Retention (Cohorts)", "RFM Analysis"])
        
        with tab1:
            st.subheader("Cohort Analysis")
            st.markdown("Deep dive into customer loyalty and retention.")
            
            # Recalculate cohorts based on filtered data? Cohorts are sensitive to start dates. 
            # We will use the full dataset for correct cohort calculation, as it depends on 'acquisition' date.
            cohort_matrix = analytics.get_cohort_matrix(df_filtered) # Note: this might skew if start date cuts off acquisition.
            # Ideally, cohorts should be calculated on full history. Let's use full df for cohorts.
            st.info("Cohort analysis uses the full dataset to ensure accurate acquisition tracking.")
            
            cohort_matrix_full = analytics.get_cohort_matrix(df)
            fig_cohort = visuals.plot_cohort_heatmap(cohort_matrix_full)
            st.pyplot(fig_cohort)
            st.caption("Percentage of customers returning in subsequent months. Darker shades indicate stronger stickiness.")
            
            with st.expander("View Cohort Data"):
                st.dataframe(cohort_matrix_full)
            
        with tab2:
            st.subheader("RFM Clustering")
            if not rfm.empty:
                st.markdown("Segmentation based on Recency, Frequency, and Monetary value.")
                
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.plotly_chart(visuals.plot_rfm_scatter(rfm), use_container_width=True)
                    st.caption("3D Interactive view: Rotate to see how high-value (Monetary) and frequent shoppers cluster together.")
                with c2:
                    st.markdown("**Segment Definitions**")
                    st.dataframe(rfm['Segment'].value_counts())
                
                st.subheader("Detailed Segment Data")
                st.dataframe(rfm.head(100), use_container_width=True)
            else:
                st.warning("RFM data not found.")

    # --- PRODUCT PERFORMANCE ---
    elif page == "Product Performance":
        st.title("Product Performance")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Top Selling Products")
            top_products = analytics.get_product_performance(df_filtered)
            
            # Improve the visuals.py for this, but for now passing data
            fig_prod = visuals.plot_top_products(top_products)
            st.plotly_chart(fig_prod, use_container_width=True)
            st.caption("Your revenue drivers. These items consistently perform well.")
            
        with col2:
            st.subheader("High Return Rates")
            st.markdown("Products with highest return rates (min. 50 sales).")
            
            product_returns = df_filtered[df_filtered['Quantity'] < 0].groupby('Description')['Quantity'].sum().abs()
            product_sales = df_filtered[df_filtered['Quantity'] > 0].groupby('Description')['Quantity'].sum()
            
            return_data = pd.DataFrame({'Returns': product_returns, 'Sales': product_sales}).fillna(0)
            return_data['ReturnRate'] = return_data['Returns'] / (return_data['Returns'] + return_data['Sales'])
            top_returns = return_data[return_data['Sales'] > 50].sort_values('ReturnRate', ascending=False).head(10)
            
            st.dataframe(top_returns[['ReturnRate', 'Returns', 'Sales']].style.format({'ReturnRate': '{:.1%}'}), use_container_width=True)
            st.caption("Items with high return rates. Worth investigating for quality control or description mismatch.")

    # --- DATA EXPLORER ---
    elif page == "Data Explorer":
        st.title("Data Explorer")
        st.markdown("Explore the raw cleaned data.")
        
        with st.expander("Filter Data"):
            country_filter = st.multiselect("Filter by Country", df['Country'].unique())
            
        if country_filter:
            show_df = df_filtered[df_filtered['Country'].isin(country_filter)]
        else:
            show_df = df_filtered
            
        st.dataframe(show_df.head(1000), use_container_width=True)
        st.write(f"Showing {len(show_df)} rows")

    # --- DOCUMENTATION ---
    elif page == "Documentation":
        st.title("Project Documentation")
        
        docs_map = {
            "Overview": "overview.md",
            "Dataset Description": "dataset_description.md",
            "Methodology": "methodology.md",
            "Key Insights": "insights.md",
            "How to Run": "how_to_run.md"
        }
        
        selection = st.pills("Section", list(docs_map.keys()), default="Overview") # st.pills is new and nice
        if not selection: selection = "Overview"

        file_path = os.path.join(DOCS_DIR, docs_map[selection])
        
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                st.markdown(f.read())
        else:
            st.info(f"Documentation file for '{selection}' is currently being written.")

if __name__ == "__main__":
    main()
