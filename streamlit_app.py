import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="E-Commerce Sales Dashboard",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# Title
st.title("🛍️ E-Commerce Sales Analytics Dashboard")
st.markdown("---")

# Sidebar
st.sidebar.header("📊 Dashboard Controls")
st.sidebar.markdown("### Project Information")
st.sidebar.info("""
**Analysis Period:** Dec 2010 - Dec 2011  
**Total Revenue:** £10.6M  
**Customers:** 4,338  
**Countries:** 38
""")
st.sidebar.markdown("---")
st.sidebar.markdown("### 📥 Data Files Required")
with st.sidebar.expander("View required files"):
    st.code("""
    - data_cleaned.csv
    - data_with_customers.csv
    - monthly_sales_summary.csv
    - product_performance.csv
    - rfm_customer_segmentation.csv
    - country_performance.csv
    """)

# Load data
@st.cache_data
def load_data():
    required_files = [
        'data_cleaned.csv', 'data_with_customers.csv', 'monthly_sales_summary.csv',
        'product_performance.csv', 'rfm_customer_segmentation.csv', 'country_performance.csv'
    ]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        st.error(f"❌ Missing files: {', '.join(missing_files)}")
        st.info("📁 Please ensure all required CSV files are in the same directory as the app.")
        st.stop()

    try:
        df_clean = pd.read_csv('data_cleaned.csv', parse_dates=['InvoiceDate'])
        df_customers = pd.read_csv('data_with_customers.csv', parse_dates=['InvoiceDate'])
        monthly_sales = pd.read_csv('monthly_sales_summary.csv')
        product_perf = pd.read_csv('product_performance.csv')
        rfm = pd.read_csv('rfm_customer_segmentation.csv')
        country_perf = pd.read_csv('country_performance.csv')
        return df_clean, df_customers, monthly_sales, product_perf, rfm, country_perf
    except Exception as e:
        st.error(f"⚠️ An unexpected error occurred while loading data: {e}")
        st.stop()

df_clean, df_customers, monthly_sales, product_perf, rfm, country_perf = load_data()

# Sidebar filters
st.sidebar.markdown("---")
st.sidebar.header("🔍 Filters")

# Date range filter
min_date = pd.to_datetime(df_clean['InvoiceDate']).min().date()
max_date = pd.to_datetime(df_clean['InvoiceDate']).max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Country filter
countries = ['All'] + sorted(df_clean['Country'].unique().tolist())
selected_country = st.sidebar.selectbox("Select Country", countries)

# Apply filters
if len(date_range) == 2:
    df_filtered = df_clean[
        (pd.to_datetime(df_clean['InvoiceDate']).dt.date >= date_range[0]) &
        (pd.to_datetime(df_clean['InvoiceDate']).dt.date <= date_range[1])
    ]
else:
    df_filtered = df_clean.copy()
    st.sidebar.warning("⚠️ Please select both start and end dates")

if selected_country != 'All':
    df_filtered = df_filtered[df_filtered['Country'] == selected_country]

if df_filtered.empty:
    st.warning("⚠️ No data matches your filters. Please adjust your selection.")
    st.stop()

# Navigation
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate to:",
    ["📊 Overview", "📈 Sales Trends", "📦 Products", "👥 Customers", "🌍 Geography"]
)

# ============================================================================
# PAGE 1: OVERVIEW
# ============================================================================
if page == "📊 Overview":
    st.header("📊 Business Overview")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = df_filtered['TotalPrice'].sum()
        st.metric(
            "💰 Total Revenue",
            f"£{total_revenue:,.0f}",
            delta=f"{(total_revenue/df_clean['TotalPrice'].sum())*100:.1f}% of total"
        )
    
    with col2:
        total_orders = df_filtered['InvoiceNo'].nunique()
        st.metric(
            "🛒 Total Orders",
            f"{total_orders:,}",
            delta=f"{(total_orders/df_clean['InvoiceNo'].nunique())*100:.1f}% of total"
        )
    
    with col3:
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        st.metric(
            "📊 Avg Order Value",
            f"£{avg_order_value:.2f}"
        )
    
    with col4:
        total_customers = df_filtered['CustomerID'].nunique()
        st.metric(
            "👥 Customers",
            f"{total_customers:,}"
        )

    st.markdown("---")
    csv = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Download Filtered Data",
        csv,
        "filtered_data.csv",
        "text/csv",
        key='download-csv'
    )
    
    st.markdown("---")
    
    # Two columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Monthly Revenue Trend")
        fig = px.line(
            monthly_sales,
            x='Month',
            y='Revenue',
            markers=True,
            title="Revenue Over Time"
        )
        fig.update_layout(height=400, showlegend=False)
        fig.update_traces(line_color='#2E86AB', line_width=3)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🏆 Top 10 Products by Revenue")
        top_10_products = product_perf.head(10)
        fig = px.bar(
            top_10_products,
            x='Total_Revenue',
            y='Description',
            orientation='h',
            title="Best Performing Products"
        )
        fig.update_layout(height=400, showlegend=False, yaxis={'categoryorder':'total ascending'})
        fig.update_traces(marker_color='#A23B72')
        st.plotly_chart(fig, use_container_width=True)
    
    # Customer Segments
    st.markdown("---")
    st.subheader("👥 Customer Segmentation")
    
    segment_counts = rfm['Customer_Segment'].value_counts()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        fig = px.pie(
            values=segment_counts.values,
            names=segment_counts.index,
            title="Customer Distribution by Segment"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        segment_summary = rfm.groupby('Customer_Segment').agg({
            'CustomerID': 'count',
            'Monetary': 'mean',
            'Frequency': 'mean'
        }).round(2)
        segment_summary.columns = ['Customer_Count', 'Avg_Spend', 'Avg_Orders']
        segment_summary = segment_summary.sort_values('Customer_Count', ascending=False)
        
        st.dataframe(
            segment_summary.style.format({
                'Avg_Spend': '£{:.2f}',
                'Avg_Orders': '{:.1f}'
            }),
            height=400
        )
    
    # Key Insights
    st.markdown("---")
    st.subheader("💡 Key Insights")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info(f"""
        **🏆 Best Month**  
        {monthly_sales.loc[monthly_sales['Revenue'].idxmax(), 'Month']}  
        £{monthly_sales['Revenue'].max():,.0f}
        """)
    
    with col2:
        st.success(f"""
        **⭐ Champion Customers**  
        {len(rfm[rfm['Customer_Segment']=='Champions']):,} customers  
        Avg Spend: £{rfm[rfm['Customer_Segment']=='Champions']['Monetary'].mean():,.0f}
        """)
    
    with col3:
        st.warning(f"""
        **⚠️ Revenue Opportunity**  
        £472K identified  
        From retention & expansion
        """)

# ============================================================================
# PAGE 2: SALES TRENDS
# ============================================================================
elif page == "📈 Sales Trends":
    st.header("📈 Sales Trends Analysis")
    
    # Monthly trend
    st.subheader("Monthly Performance")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_sales['Month'],
        y=monthly_sales['Revenue'],
        mode='lines+markers',
        name='Revenue',
        line=dict(color='#2E86AB', width=3),
        marker=dict(size=10)
    ))
    fig.update_layout(height=400, showlegend=True)
    st.plotly_chart(fig, use_container_width=True)
    
    # Day of week analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📅 Sales by Day of Week")
        dow_sales = df_filtered.groupby('DayOfWeek')['TotalPrice'].sum().reindex(
            ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        )
        fig = px.bar(
            x=dow_sales.index,
            y=dow_sales.values,
            labels={'x': 'Day', 'y': 'Revenue'},
            title="Which days perform best?"
        )
        fig.update_traces(marker_color='#F18F01')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("⏰ Sales by Hour")
        hourly_sales = df_filtered.groupby('Hour')['TotalPrice'].sum()
        fig = px.line(
            x=hourly_sales.index,
            y=hourly_sales.values,
            labels={'x': 'Hour', 'y': 'Revenue'},
            markers=True,
            title="Peak shopping hours"
        )
        fig.update_traces(line_color='#06A77D', line_width=3)
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE 3: PRODUCTS
# ============================================================================
elif page == "📦 Products":
    st.header("📦 Product Performance Analysis")
    
    # Top products
    st.subheader("🏆 Top 20 Products by Revenue")
    top_20 = product_perf.head(20)
    
    fig = px.bar(
        top_20,
        x='Total_Revenue',
        y='Description',
        orientation='h',
        color='Total_Revenue',
        color_continuous_scale='Blues'
    )
    fig.update_layout(height=600, yaxis={'categoryorder':'total ascending'}, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Product metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📦 Total Products", f"{len(product_perf):,}")
    
    with col2:
        products_80 = len(product_perf[product_perf['Revenue_Percentage'] <= 80])
        st.metric("🎯 Products (80% Revenue)", f"{products_80:,}")
    
    with col3:
        st.metric("💰 Avg Product Revenue", f"£{product_perf['Total_Revenue'].mean():,.0f}")
    
    # Pareto Analysis
    st.markdown("---")
    st.subheader("📊 Revenue Concentration (Pareto Analysis)")
    
    fig = go.Figure()
    top_100 = product_perf.head(100)
    fig.add_trace(go.Scatter(
        x=list(range(len(top_100))),
        y=top_100['Revenue_Percentage'],
        fill='tozeroy',
        name='Cumulative Revenue %',
        line=dict(color='#A23B72', width=3)
    ))
    fig.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="80%")
    fig.update_layout(
        xaxis_title="Number of Products",
        yaxis_title="Cumulative Revenue %",
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.info("💡 **Insight:** The top 836 products (20.1%) generate 80% of total revenue")

# ============================================================================
# PAGE 4: CUSTOMERS
# ============================================================================
elif page == "👥 Customers":
    st.header("👥 Customer Analysis")
    
    # RFM Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👥 Total Customers", f"{len(rfm):,}")
    
    with col2:
        champions = len(rfm[rfm['Customer_Segment']=='Champions'])
        st.metric("⭐ Champions", f"{champions:,}", delta=f"{champions/len(rfm)*100:.1f}%")
    
    with col3:
        at_risk = len(rfm[rfm['Customer_Segment']=='At Risk'])
        st.metric("⚠️ At Risk", f"{at_risk:,}", delta=f"{at_risk/len(rfm)*100:.1f}%")
    
    with col4:
        st.metric("💰 Avg CLV", f"£{rfm['Monetary'].mean():,.0f}")
    
    st.markdown("---")
    
    # Segment distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Customer Segments")
        segment_counts = rfm['Customer_Segment'].value_counts()
        fig = px.pie(
            values=segment_counts.values,
            names=segment_counts.index,
            hole=0.4
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("RFM Score Distribution")
        fig = px.histogram(
            rfm,
            x='RFM_Score',
            nbins=15,
            color_discrete_sequence=['#2E86AB']
        )
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Top customers
    st.markdown("---")
    st.subheader("🏆 Top 20 Customers by Value")
    top_customers = rfm.nlargest(20, 'Monetary')[['CustomerID', 'Recency', 'Frequency', 'Monetary', 'Customer_Segment']]
    st.dataframe(
        top_customers.style.format({
            'CustomerID': '{:.0f}',
            'Recency': '{:.0f} days',
            'Frequency': '{:.0f}',
            'Monetary': '£{:,.2f}'
        }),
        height=400
    )

# ============================================================================
# PAGE 5: GEOGRAPHY
# ============================================================================
elif page == "🌍 Geography":
    st.header("🌍 Geographic Performance")
    
    # Country metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🌍 Total Countries", f"{len(country_perf)}")
    
    with col2:
        uk_pct = country_perf[country_perf['Country']=='United Kingdom']['Revenue_Pct'].values[0]
        st.metric("🇬🇧 UK Market Share", f"{uk_pct:.1f}%")
    
    with col3:
        intl_revenue = country_perf[country_perf['Country']!='United Kingdom']['Total_Revenue'].sum()
        st.metric("🌍 International Revenue", f"£{intl_revenue:,.0f}")
    
    with col4:
        top_intl = country_perf[country_perf['Country']!='United Kingdom'].iloc[0]
        st.metric("🏆 Top Intl Market", top_intl['Country'])
    
    st.markdown("---")
    
    # Top countries
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Top 15 Countries by Revenue")
        top_15_countries = country_perf.head(15)
        fig = px.bar(
            top_15_countries,
            x='Total_Revenue',
            y='Country',
            orientation='h',
            color='Total_Revenue',
            color_continuous_scale='Viridis'
        )
        fig.update_layout(height=500, yaxis={'categoryorder':'total ascending'}, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Market Distribution")
        market_data = pd.DataFrame({
            'Market': ['UK', 'International'],
            'Revenue': [
                country_perf[country_perf['Country']=='United Kingdom']['Total_Revenue'].values[0],
                country_perf[country_perf['Country']!='United Kingdom']['Total_Revenue'].sum()
            ]
        })
        fig = px.pie(
            market_data,
            values='Revenue',
            names='Market',
            hole=0.4,
            color_discrete_sequence=['#2E86AB', '#F18F01']
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    # Country table
    st.markdown("---")
    st.subheader("📊 Detailed Country Performance")
    st.dataframe(
        country_perf.style.format({
            'Total_Revenue': '£{:,.2f}',
            'Total_Orders': '{:,.0f}',
            'Unique_Customers': '{:,.0f}',
            'Avg_Order_Value': '£{:.2f}',
            'Revenue_per_Customer': '£{:.2f}',
            'Revenue_Pct': '{:.2f}%'
        }),
        height=400
    )

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center'>
        <p>🛍️ E-Commerce Sales Analytics Dashboard | Built with Streamlit</p>
        <p>Data Source: UCI Machine Learning Repository | Analysis Period: Dec 2010 - Dec 2011</p>
        <p><a href='https://github.com/ggotua/E-Commerce-Sales-Analysis'>📂 View Source Code</a></p>
    </div>
    """, unsafe_allow_html=True)
