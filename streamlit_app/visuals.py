import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# Professional Color Palette
COLOR_PALETTE = px.colors.qualitative.Prism

def plot_revenue_trend(monthly_revenue):
    """Plots monthly revenue trend using Plotly"""
    monthly_revenue.index = monthly_revenue.index.astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_revenue.index, 
        y=monthly_revenue.values,
        mode='lines+markers',
        name='Revenue',
        line=dict(color='#2E86C1', width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title='Monthly Revenue Trend',
        xaxis_title='Month',
        yaxis_title='Revenue ($)',
        template='plotly_white',
        hovermode='x unified'
    )
    return fig

def plot_cohort_heatmap(retention_matrix):
    """Plots cohort retention heatmap using Seaborn/Matplotlib (Better for huge matrices than Plotly sometimes, but let's stick to it for now)"""
    # Improving the look
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(retention_matrix, annot=True, fmt='.0%', cmap='Blues', vmin=0.0, vmax=0.5, ax=ax, cbar=False)
    ax.set_title('Cohort Retention Rates', fontsize=14)
    ax.set_ylabel('Cohort Month', fontsize=12)
    ax.set_xlabel('Month After Acquisition', fontsize=12)
    return fig

def plot_rfm_distribution(rfm_data):
    """Plots RFM segment distribution"""
    segment_counts = rfm_data['Segment'].value_counts().reset_index()
    segment_counts.columns = ['Segment', 'Count']
    
    fig = px.bar(
        segment_counts, 
        x='Segment', 
        y='Count', 
        color='Segment',
        text='Count',
        title='Customer Segments Distribution',
        color_discrete_sequence=COLOR_PALETTE
    )
    
    fig.update_traces(textposition='outside')
    fig.update_layout(
        template='plotly_white',
        xaxis_title='',
        yaxis_title='Number of Customers',
        showlegend=False
    )
    return fig

def plot_top_products(product_revenue):
    """Plots top products by revenue"""
    fig = px.bar(
        x=product_revenue.values, 
        y=product_revenue.index, 
        orientation='h',
        title='Top 10 Products by Revenue',
        text=product_revenue.values,
        color=product_revenue.values,
        color_continuous_scale='Blues'
    )
    
    fig.update_traces(texttemplate='$%{text:.2s}', textposition='outside')
    fig.update_layout(
        yaxis={'categoryorder':'total ascending', 'title': ''},
        xaxis={'title': 'Revenue ($)'},
        template='plotly_white',
        coloraxis_showscale=False
    )
    return fig

def plot_rfm_scatter(rfm_data):
    """3D Scatter plot of Recency, Frequency, Monetary"""
    fig = px.scatter_3d(
        rfm_data, 
        x='Recency', 
        y='Frequency', 
        z='Monetary',
        color='Segment', 
        size='Monetary', 
        opacity=0.6,
        size_max=30,
        title='RFM Customer Segmentation (3D)',
        color_discrete_sequence=COLOR_PALETTE
    )
    
    fig.update_layout(
        scene = dict(
            xaxis_title='Recency (Days)',
            yaxis_title='Frequency (Orders)',
            zaxis_title='Monetary Value ($)'
        ),
        template='plotly_white',
        margin=dict(l=0, r=0, b=0, t=40)
    )
    return fig
