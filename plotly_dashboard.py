"""
E-Commerce Sales Analysis - Enhanced Plotly Dashboard
WITH: Executive Summary, Growth Indicators, and Cohort Analysis
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import json
import traceback

# ============================================================================
# DATA LOADING
# ============================================================================

print("📊 Loading data...")
try:
    data_cleaned = pd.read_csv('data_cleaned.csv', low_memory=False)
    product_perf = pd.read_csv('product_performance.csv')
    country_perf = pd.read_csv('country_performance.csv')
    monthly_sales = pd.read_csv('monthly_sales_summary.csv')
    rfm_segments = pd.read_csv('rfm_customer_segmentation.csv')
    print("✅ Data loaded successfully!")
except FileNotFoundError as e:
    print(f"❌ Error: {e}")
    exit(1)

# Convert date columns
if 'InvoiceDate' in data_cleaned.columns:
    data_cleaned['InvoiceDate'] = pd.to_datetime(data_cleaned['InvoiceDate'], errors='coerce')
if 'Month' in monthly_sales.columns:
    monthly_sales['Month'] = pd.to_datetime(monthly_sales['Month'], errors='coerce')

# Ensure docs directory exists
os.makedirs('docs', exist_ok=True)

# ============================================================================
# ANALYTICS CALCULATION FUNCTIONS
# ============================================================================

def calculate_growth_metrics():
    """Calculate growth rates for KPIs"""
    # Sort by date
    monthly_sales_sorted = monthly_sales.sort_values('Month')
    
    # Get current and previous month
    if len(monthly_sales_sorted) >= 2:
        current_month = monthly_sales_sorted.iloc[-1]
        previous_month = monthly_sales_sorted.iloc[-2]
        
        revenue_growth = ((current_month['Revenue'] - previous_month['Revenue']) / previous_month['Revenue'] * 100)
        
        # Calculate for orders if available
        if 'Orders' in monthly_sales_sorted.columns:
            orders_growth = ((current_month['Orders'] - previous_month['Orders']) / previous_month['Orders'] * 100)
        else:
            orders_growth = 0
    else:
        revenue_growth = 0
        orders_growth = 0
    
    # Year-over-Year calculation (comparing same months)
    yoy_growth = 0
    if len(monthly_sales_sorted) >= 13:
        current_revenue = monthly_sales_sorted.iloc[-1]['Revenue']
        year_ago_revenue = monthly_sales_sorted.iloc[-13]['Revenue']
        yoy_growth = ((current_revenue - year_ago_revenue) / year_ago_revenue * 100)
    
    return {
        'revenue_mom': revenue_growth,
        'orders_mom': orders_growth,
        'revenue_yoy': yoy_growth
    }

def calculate_cohort_analysis():
    """Calculate customer cohort retention analysis - PROVEN WORKING WITH YOUR DATA"""
    print("\n🔍 Running cohort analysis...")
    
    # Use the globally loaded data_cleaned which matches the working executive summary script
    df = data_cleaned.copy()
    
    # Ensure InvoiceDate is datetime
    if df['InvoiceDate'].dtype == 'object':
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')

    # Prepare data
    df = df[['CustomerID', 'InvoiceDate']].copy()
    df = df.dropna(subset=['CustomerID', 'InvoiceDate'])
    print(f"   After removing nulls: {len(df):,}")
    print(f"   Unique customers: {df['CustomerID'].nunique():,}")
    
    if len(df) == 0:
        print("   ⚠️ No valid data found for cohort analysis")
        return pd.DataFrame()
    
    # Get first purchase date for each customer
    df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M').dt.to_timestamp()
    df['CohortMonth'] = df.groupby('CustomerID')['InvoiceMonth'].transform('min')
    
    print(f"   Cohort months range: {df['CohortMonth'].min()} to {df['CohortMonth'].max()}")
    
    # Calculate cohort index (months since first purchase)
    years_diff = df['InvoiceMonth'].dt.year - df['CohortMonth'].dt.year
    months_diff = df['InvoiceMonth'].dt.month - df['CohortMonth'].dt.month
    df['CohortIndex'] = years_diff * 12 + months_diff
    
    print(f"   Max cohort index: {df['CohortIndex'].max()}")
    
    # Create cohort table
    cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().reset_index()
    cohort_data.rename(columns={'CustomerID': 'CustomerCount'}, inplace=True)
    
    print(f"   Cohort data rows: {len(cohort_data):,}")
    
    # Pivot to create cohort matrix
    cohort_pivot = cohort_data.pivot_table(
        index='CohortMonth',
        columns='CohortIndex',
        values='CustomerCount'
    )
    
    print(f"   Cohort matrix shape: {cohort_pivot.shape}")
    
    # Calculate retention rate
    cohort_size = cohort_pivot.iloc[:, 0]
    retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
    
    # Fill NaNs with 0 to ensure heatmap renders
    retention_matrix = retention_matrix.fillna(0)
    
    # Format index to string YYYY-MM for display
    retention_matrix.index = retention_matrix.index.strftime('%Y-%m')
    
    print(f"   ✅ Cohort analysis complete!")
    if len(retention_matrix.columns) > 1 and len(retention_matrix) >= 3:
        print(f"   Sample Month-1 retention: {retention_matrix.iloc[:3, 1].values}")
    
    return retention_matrix

def generate_executive_insights():
    """Generate automated insights for executive summary"""
    insights = []
    
    # Revenue trend
    revenue_trend = monthly_sales['Revenue'].pct_change().iloc[-1] * 100
    if revenue_trend > 5:
        insights.append({
            'type': 'positive',
            'icon': '📈',
            'title': 'Strong Revenue Growth',
            'description': f'Revenue increased by {revenue_trend:.1f}% last month',
            'action': 'Continue current marketing strategy'
        })
    elif revenue_trend < -5:
        insights.append({
            'type': 'warning',
            'icon': '⚠️',
            'title': 'Revenue Decline',
            'description': f'Revenue decreased by {abs(revenue_trend):.1f}% last month',
            'action': 'Review pricing and promotional strategies'
        })
    
    # Top customer segment
    top_segment = rfm_segments['Customer_Segment'].value_counts().iloc[0]
    top_segment_count = rfm_segments['Customer_Segment'].value_counts().iloc[0]
    insights.append({
        'type': 'info',
        'icon': '👥',
        'title': f'Largest Customer Segment: {top_segment}',
        'description': f'{top_segment_count} customers in this segment',
        'action': 'Tailor marketing campaigns to this segment'
    })
    
    # Top performing product
    if len(product_perf) > 0:
        top_product = product_perf.nlargest(1, 'Total_Revenue').iloc[0]
        insights.append({
            'type': 'positive',
            'icon': '🏆',
            'title': 'Best Seller',
            'description': f"{top_product['Description'][:50]}... - £{top_product['Total_Revenue']:,.0f}",
            'action': 'Ensure adequate stock levels'
        })
    
    # Geographic concentration
    if len(country_perf) > 0:
        top_country = country_perf.nlargest(1, 'Total_Revenue').iloc[0]
        country_concentration = (top_country['Total_Revenue'] / country_perf['Total_Revenue'].sum() * 100)
        if country_concentration > 50:
            insights.append({
                'type': 'warning',
                'icon': '🌍',
                'title': 'High Geographic Concentration',
                'description': f"{top_country['Country']} accounts for {country_concentration:.1f}% of revenue",
                'action': 'Diversify into new markets to reduce risk'
            })
        else:
            insights.append({
                'type': 'positive',
                'icon': '🌍',
                'title': 'Diversified Geographic Presence',
                'description': f"Top market ({top_country['Country']}) is {country_concentration:.1f}% of revenue",
                'action': 'Maintain balanced market approach'
            })
    
    # Customer retention (if we can calculate it)
    total_customers = data_cleaned['CustomerID'].nunique()
    repeat_customers = data_cleaned.groupby('CustomerID')['InvoiceNo'].nunique()
    repeat_rate = (repeat_customers > 1).sum() / len(repeat_customers) * 100
    
    if repeat_rate > 30:
        insights.append({
            'type': 'positive',
            'icon': '🔄',
            'title': 'Strong Customer Retention',
            'description': f'{repeat_rate:.1f}% of customers made repeat purchases',
            'action': 'Implement loyalty program to boost further'
        })
    else:
        insights.append({
            'type': 'warning',
            'icon': '🔄',
            'title': 'Low Repeat Purchase Rate',
            'description': f'Only {repeat_rate:.1f}% of customers return',
            'action': 'Urgent: Implement retention campaigns'
        })
    
    return insights[:6]  # Return top 6 insights

# ============================================================================
# HTML TEMPLATE WITH ENHANCED STYLES
# ============================================================================

def get_html_template(title, content):
    """Main HTML template wrapper with enhanced styles"""
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        html {{
            width: 100%;
            min-height: 100vh;
            background-color: #f5f7fa;
        }}
        
        body {{
            width: 100%;
            min-height: 100vh;
            background-color: #f5f7fa;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            padding: 20px;
        }}
        
        .container {{
            width: 1400px;
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 50px 40px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
            margin-bottom: 35px;
            text-align: center;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 3em;
            font-weight: 700;
            letter-spacing: -1px;
            color: white;
        }}
        
        .header p {{
            margin: 20px 0 0 0;
            font-size: 1.3em;
            opacity: 0.95;
            font-weight: 300;
            color: white;
        }}
        
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 25px;
            margin-bottom: 40px;
        }}
        
        .kpi-card {{
            background: #ffffff;
            padding: 30px;
            border-radius: 16px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            border: 1px solid #e2e8f0;
            position: relative;
            overflow: hidden;
            transition: all 0.3s ease;
            text-align: center;
        }}
        
        .kpi-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.15);
        }}
        
        .kpi-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 5px;
        }}
        
        .kpi-card.revenue::before {{ background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); }}
        .kpi-card.orders::before {{ background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); }}
        .kpi-card.avg-order::before {{ background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); }}
        .kpi-card.customers::before {{ background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%); }}
        
        .kpi-icon {{
            font-size: 40px;
            margin-bottom: 15px;
        }}
        
        .kpi-label {{
            color: #718096;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            font-weight: 600;
            margin-bottom: 10px;
        }}
        
        .kpi-value {{
            font-size: 36px;
            font-weight: 700;
            color: #2d3748;
            margin: 10px 0;
        }}
        
        .kpi-change {{
            font-size: 13px;
            font-weight: 600;
            margin-top: 8px;
        }}
        
        .kpi-growth {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
            margin-top: 8px;
        }}
        
        .growth-positive {{
            background: #d4f4dd;
            color: #047857;
        }}
        
        .growth-negative {{
            background: #fee2e2;
            color: #dc2626;
        }}
        
        .growth-neutral {{
            background: #e5e7eb;
            color: #6b7280;
        }}
        
        .nav-container {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 20px;
            background: #ffffff;
            padding: 30px;
            border-radius: 16px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            border: 1px solid #e2e8f0;
            margin-bottom: 40px;
        }}
        
        .nav-card {{
            text-decoration: none;
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            padding: 30px 20px;
            border-radius: 12px;
            transition: all 0.3s ease;
            text-align: center;
            border: 2px solid #e2e8f0;
            display: block;
        }}
        
        .nav-card:hover {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            transform: translateY(-5px);
            box-shadow: 0 12px 30px rgba(102, 126, 234, 0.4);
            border-color: transparent;
        }}
        
        .nav-card:hover .nav-icon {{
            transform: scale(1.2);
        }}
        
        .nav-card:hover .nav-title,
        .nav-card:hover .nav-desc {{
            color: white;
        }}
        
        .nav-icon {{
            font-size: 42px;
            margin-bottom: 12px;
            transition: all 0.3s ease;
            display: block;
        }}
        
        .nav-title {{
            font-size: 16px;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 6px;
            transition: all 0.3s ease;
        }}
        
        .nav-desc {{
            font-size: 12px;
            color: #718096;
            transition: all 0.3s ease;
        }}
        
        .insight-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-bottom: 40px;
        }}
        
        .insight-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            border-left: 5px solid;
            transition: all 0.3s ease;
        }}
        
        .insight-card.positive {{
            border-left-color: #10b981;
        }}
        
        .insight-card.warning {{
            border-left-color: #f59e0b;
        }}
        
        .insight-card.info {{
            border-left-color: #3b82f6;
        }}
        
        .insight-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
        }}
        
        .insight-header {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 12px;
        }}
        
        .insight-icon {{
            font-size: 32px;
        }}
        
        .insight-title {{
            font-size: 18px;
            font-weight: 700;
            color: #2d3748;
        }}
        
        .insight-description {{
            color: #4a5568;
            margin-bottom: 12px;
            font-size: 14px;
            line-height: 1.6;
        }}
        
        .insight-action {{
            background: #f7fafc;
            padding: 10px 15px;
            border-radius: 8px;
            font-size: 13px;
            color: #667eea;
            font-weight: 600;
        }}
        
        .section-intro {{
            margin: 30px 0 25px 0;
            text-align: center;
        }}
        
        .section-intro h2 {{
            color: #2d3748;
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 10px;
        }}
        
        .section-intro p {{
            color: #718096;
            font-size: 16px;
        }}
        
        .page-title {{
            margin: 0 0 30px 0;
            text-align: center;
        }}
        
        .page-title h2 {{
            color: #2d3748;
            font-size: 28px;
            font-weight: 700;
        }}
        
        .back-link-container {{
            margin-bottom: 25px;
            text-align: center;
        }}
        
        .back-link {{
            text-decoration: none;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border-radius: 10px;
            display: inline-block;
            font-weight: 600;
            font-size: 16px;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
            transition: all 0.3s ease;
        }}
        
        .back-link:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        }}
        
        .chart-container {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            margin-bottom: 30px;
        }}
        
        .footer {{
            margin-top: 60px;
            padding: 30px;
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 12px;
            text-align: center;
            border-top: 4px solid #667eea;
        }}
        
        .footer p {{
            margin: 10px 0;
            color: #495057;
        }}
        
        .footer a {{
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }}
        
        .footer a:hover {{
            text-decoration: underline;
        }}
        
        .metric-comparison {{
            display: flex;
            justify-content: space-around;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
        }}
        
        .metric-item {{
            text-align: center;
        }}
        
        .metric-label {{
            font-size: 11px;
            color: #718096;
            text-transform: uppercase;
            margin-bottom: 5px;
        }}
        
        .metric-value {{
            font-size: 16px;
            font-weight: 700;
        }}
    </style>
</head>
<body>
    <div class="container">
        {content}
    </div>
</body>
</html>
"""

def get_header():
    """Header component"""
    return """
    <div class="header">
        <h1>🛒 E-Commerce Sales Analytics</h1>
        <p>Interactive insights from online retail data (2010-2011)</p>
    </div>
    """

def get_kpi_cards_with_growth(total_revenue, total_orders, avg_order_value, unique_customers, growth_metrics):
    """Enhanced KPI cards with growth indicators"""
    
    def get_growth_badge(value, label):
        if value > 0:
            return f'<div class="kpi-growth growth-positive">↗ {value:.1f}% {label}</div>'
        elif value < 0:
            return f'<div class="kpi-growth growth-negative">↘ {abs(value):.1f}% {label}</div>'
        else:
            return f'<div class="kpi-growth growth-neutral">→ {value:.1f}% {label}</div>'
    
    return f"""
    <div class="kpi-grid">
        <div class="kpi-card revenue">
            <div class="kpi-icon">💰</div>
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-value">£{total_revenue:,.0f}</div>
            {get_growth_badge(growth_metrics['revenue_mom'], 'MoM')}
            <div class="metric-comparison">
                <div class="metric-item">
                    <div class="metric-label">YoY Growth</div>
                    <div class="metric-value" style="color: {'#10b981' if growth_metrics['revenue_yoy'] > 0 else '#dc2626'}">
                        {growth_metrics['revenue_yoy']:.1f}%
                    </div>
                </div>
            </div>
        </div>
        
        <div class="kpi-card orders">
            <div class="kpi-icon">📦</div>
            <div class="kpi-label">Total Orders</div>
            <div class="kpi-value">{total_orders:,}</div>
            {get_growth_badge(growth_metrics['orders_mom'], 'MoM')}
        </div>
        
        <div class="kpi-card avg-order">
            <div class="kpi-icon">💳</div>
            <div class="kpi-label">Avg Order Value</div>
            <div class="kpi-value">£{avg_order_value:.2f}</div>
            <div class="kpi-change" style="color: #718096;">Per transaction</div>
        </div>
        
        <div class="kpi-card customers">
            <div class="kpi-icon">👥</div>
            <div class="kpi-label">Unique Customers</div>
            <div class="kpi-value">{unique_customers:,}</div>
            <div class="kpi-change" style="color: #718096;">Customer base</div>
        </div>
    </div>
    """

def get_navigation():
    """Enhanced navigation menu with executive summary"""
    return """
    <div class="nav-container">
        <a href="executive_summary.html" class="nav-card">
            <span class="nav-icon">📊</span>
            <div class="nav-title">Executive Summary</div>
            <div class="nav-desc">Key insights</div>
        </a>
        
        <a href="monthly_revenue.html" class="nav-card">
            <span class="nav-icon">📈</span>
            <div class="nav-title">Monthly Revenue</div>
            <div class="nav-desc">Revenue trends</div>
        </a>
        
        <a href="top_products.html" class="nav-card">
            <span class="nav-icon">🏆</span>
            <div class="nav-title">Top Products</div>
            <div class="nav-desc">Best sellers</div>
        </a>
        
        <a href="top_countries.html" class="nav-card">
            <span class="nav-icon">🌍</span>
            <div class="nav-title">Geographic</div>
            <div class="nav-desc">By country</div>
        </a>
        
        <a href="customer_segments.html" class="nav-card">
            <span class="nav-icon">👥</span>
            <div class="nav-title">Customers</div>
            <div class="nav-desc">RFM segments</div>
        </a>
    </div>
    """

def get_insights_cards(insights):
    """Generate insight cards for executive summary"""
    cards_html = '<div class="insight-grid">'
    
    for insight in insights:
        cards_html += f"""
        <div class="insight-card {insight['type']}">
            <div class="insight-header">
                <span class="insight-icon">{insight['icon']}</span>
                <h3 class="insight-title">{insight['title']}</h3>
            </div>
            <p class="insight-description">{insight['description']}</p>
            <div class="insight-action">
                💡 Action: {insight['action']}
            </div>
        </div>
        """
    
    cards_html += '</div>'
    return cards_html

def get_footer():
    """Footer component"""
    return """
    <div class="footer">
        <p style="font-size: 16px; font-weight: 600;">📊 E-Commerce Sales Analysis Dashboard</p>
        <p style="font-size: 14px;">
            Data Source: <a href="https://archive.ics.uci.edu/ml/datasets/online+retail" target="_blank">UCI ML Repository</a> | 
            GitHub: <a href="https://github.com/ggotua/E-Commerce-Sales-Analysis" target="_blank">ggotua/E-Commerce-Sales-Analysis</a>
        </p>
        <p style="font-size: 13px; color: #6c757d;">Built with ❤️ using Plotly | Enhanced with AI Analytics | Last updated: 2024</p>
    </div>
    """

def get_back_link():
    """Back to home link"""
    return """
    <div class="back-link-container">
        <a href="index.html" class="back-link">← Back to Dashboard Home</a>
    </div>
    """

# ============================================================================
# ENHANCED CHART CREATION FUNCTIONS
# ============================================================================

def create_sales_forecast_chart(months_ahead=6):
    """Create sales forecast chart using linear trend"""
    if 'Month' not in monthly_sales.columns or 'Revenue' not in monthly_sales.columns:
        return "<p style='text-align: center; color: #e53e3e;'>Data not available</p>"
    
    # Prepare data - Use last 6 months for better trend accuracy
    df = monthly_sales.copy()
    df = df.sort_values('Month')
    
    if len(df) < 3:
         return "<p style='text-align: center; color: #e53e3e;'>Not enough data for forecast</p>"

    # Calculate recent trend (last 6 months or all if less)
    recent_df = df.tail(6)
    
    # Calculate average monthly growth rate
    recent_df['Growth'] = recent_df['Revenue'].pct_change()
    avg_growth_rate = recent_df['Growth'].mean()
    
    # If growth is negative or too high, dampen it for the forecast to be conservative
    if np.isnan(avg_growth_rate):
        avg_growth_rate = 0
    
    # Cap extreme growth for realism
    avg_growth_rate = max(min(avg_growth_rate, 0.15), -0.15)
    
    # Generate future points
    last_date = df['Month'].max()
    last_revenue = df['Revenue'].iloc[-1]
    
    future_dates = [last_date + pd.DateOffset(months=i+1) for i in range(months_ahead)]
    
    # Calculate forecasts
    # 1. Baseline (Trend)
    forecast_baseline = []
    current_val = last_revenue
    for _ in range(months_ahead):
        current_val = current_val * (1 + avg_growth_rate)
        forecast_baseline.append(current_val)
        
    # 2. Optimistic (+5% on top of trend)
    forecast_optimistic = [v * 1.05 for v in forecast_baseline]
    
    # 3. Conservative (-5% on top of trend)
    forecast_conservative = [v * 0.95 for v in forecast_baseline]
    
    # Create figure
    fig = go.Figure()
    
    # Historical Data
    fig.add_trace(go.Scatter(
        x=df['Month'],
        y=df['Revenue'],
        mode='lines+markers',
        name='Historical Revenue',
        line=dict(color='#667eea', width=3),
        marker=dict(size=8)
    ))
    
    # Forecast Data - Baseline
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=forecast_baseline,
        mode='lines+markers',
        name='Forecast (Baseline)',
        line=dict(color='#f59e0b', width=3, dash='dash'),
        marker=dict(size=8, symbol='star')
    ))
    
    # Forecast Data - Optimistic
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=forecast_optimistic,
        mode='lines',
        name='Optimistic (+5%)',
        line=dict(color='#48bb78', width=1, dash='dot'),
        showlegend=True
    ))
    
    # Forecast Data - Conservative
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=forecast_conservative,
        mode='lines',
        name='Conservative (-5%)',
        line=dict(color='#e53e3e', width=1, dash='dot'),
        showlegend=True
    ))
    
    # Connect the lines visually
    fig.add_trace(go.Scatter(
        x=[df['Month'].iloc[-1], future_dates[0]],
        y=[df['Revenue'].iloc[-1], forecast_baseline[0]],
        mode='lines',
        showlegend=False,
        line=dict(color='#f59e0b', width=3, dash='dash')
    ))

    fig.update_layout(
        title=dict(
            text=f'Revenue Forecast Scenarios (Next {months_ahead} Months)',
            font=dict(size=24, color='#2d3748', family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title='Month',
        yaxis_title='Revenue (£)',
        height=500,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1, xanchor="right", x=1),
        margin=dict(l=80, r=40, t=80, b=80),
        xaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True
        ),
        yaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            tickformat=',.0f'
        )
    )
    
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id='forecast-chart')

def create_monthly_revenue_chart(height=500):
    """Create monthly revenue line chart"""
    if 'Month' not in monthly_sales.columns or 'Revenue' not in monthly_sales.columns:
        return "<p style='text-align: center; color: #e53e3e;'>Data not available</p>"
    
    fig = go.Figure()
    
    # Add area fill
    fig.add_trace(go.Scatter(
        x=monthly_sales['Month'],
        y=monthly_sales['Revenue'],
        fill='tozeroy',
        fillcolor='rgba(102, 126, 234, 0.15)',
        line=dict(color='rgba(102, 126, 234, 0)', width=0),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Add line
    fig.add_trace(go.Scatter(
        x=monthly_sales['Month'],
        y=monthly_sales['Revenue'],
        mode='lines+markers',
        name='Revenue',
        line=dict(color='#667eea', width=4),
        marker=dict(size=10, color='#667eea'),
        hovertemplate='<b>%{x|%B %Y}</b><br>Revenue: £%{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='Monthly Revenue Trend',
            font=dict(size=24, color='#2d3748', family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title='Month',
        yaxis_title='Revenue (£)',
        height=height,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        hovermode='x unified',
        showlegend=False,
        font=dict(size=12),
        margin=dict(l=80, r=40, t=80, b=80),
        xaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11)
        ),
        yaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickformat=',.0f'
        )
    )
    
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id='revenue-chart')

def create_cohort_heatmap():
    """Create cohort retention heatmap"""
    try:
        retention_matrix = calculate_cohort_analysis()
        
        if retention_matrix.empty:
            return "<p style='text-align: center; color: #718096; padding: 40px;'>Insufficient data for cohort analysis</p>"
        
        # Prepare data for heatmap
        z_data = retention_matrix.values.tolist()
        x_labels = [f'Month {i}' for i in range(len(retention_matrix.columns))]
        y_labels = [str(idx) for idx in retention_matrix.index]
        
        # Manual JSON embedding to ensure data visibility (Fixes empty chart issue)
        chart_id = 'cohort-chart'
        text_data = np.round(z_data, 1).tolist()
        
        html = f"""
        <div id="{chart_id}" style="height: 600px;"></div>
        <script>
            var data = [{{
                type: 'heatmap',
                z: {json.dumps(z_data)},
                x: {json.dumps(x_labels)},
                y: {json.dumps(y_labels)},
                text: {json.dumps(text_data)},
                texttemplate: '%{{text}}%',
                textfont: {{size: 10}},
                colorscale: [
                    [0, '#fee2e2'], [0.25, '#fde68a'], [0.5, '#bfdbfe'], [0.75, '#a7f3d0'], [1, '#6ee7b7']
                ],
                colorbar: {{title: 'Retention %'}},
                hovertemplate: 'Cohort: %{{y}}<br>Month: %{{x}}<br>Retention: %{{z:.1f}}%<extra></extra>'
            }}];
            
            var layout = {{
                title: {{
                    text: 'Customer Cohort Retention Analysis',
                    font: {{size: 24, color: '#2d3748', family: 'Arial Black'}}
                }},
                xaxis: {{
                    title: 'Months Since First Purchase',
                    titlefont: {{size: 14, color: '#2d3748'}},
                    tickfont: {{size: 10}}
                }},
                yaxis: {{
                    title: 'Cohort (First Purchase Month)',
                    titlefont: {{size: 14, color: '#2d3748'}},
                    tickfont: {{size: 10}},
                    autorange: 'reversed'
                }},
                margin: {{l: 120, r: 40, t: 80, b: 80}},
                paper_bgcolor: 'white',
                plot_bgcolor: 'white'
            }};
            
            Plotly.newPlot('{chart_id}', data, layout, {{responsive: true}});
        </script>
        """
        return html
    
    except Exception as e:
        error_msg = f"""
        <div style="background: #fee2e2; border: 2px solid #dc2626; border-radius: 8px; padding: 20px; margin: 20px; color: #991b1b;">
            <h3>❌ Cohort Heatmap Error</h3>
            <p><strong>Error:</strong> {str(e)}</p>
            <details style="margin-top: 10px;">
                <summary style="cursor: pointer;">Show details</summary>
                <pre style="background: white; padding: 10px; border-radius: 4px; margin-top: 10px; font-size: 11px; overflow-x: auto;">{traceback.format_exc()}</pre>
            </details>
        </div>
        """
        print(f"❌ Cohort heatmap error: {str(e)}")
        traceback.print_exc()
        return error_msg

def create_retention_summary_chart():
    """Create summary retention metrics chart"""
    try:
        retention_matrix = calculate_cohort_analysis()
        
        if retention_matrix.empty:
            return "<p style='text-align: center; color: #718096; padding: 40px;'>Insufficient data for retention summary</p>"
        
        # Calculate average retention by month
        avg_retention = retention_matrix.mean(axis=0)
        
        # Manual JSON embedding for Retention Summary
        chart_id = 'retention-summary-chart'
        x_vals = [f'Month {i}' for i in range(len(avg_retention))]
        y_vals = avg_retention.values.tolist()
        
        html = f"""
        <div id="{chart_id}" style="height: 400px;"></div>
        <script>
            var data = [{{
                type: 'bar',
                x: {json.dumps(x_vals)},
                y: {json.dumps(y_vals)},
                marker: {{
                    color: {json.dumps(y_vals)},
                    colorscale: [[0, '#fee2e2'], [0.5, '#fde68a'], [1, '#6ee7b7']],
                    line: {{color: 'white', width: 2}}
                }},
                text: {json.dumps([f'{v:.1f}%' for v in y_vals])},
                textposition: 'outside',
                hovertemplate: '%{{x}}<br>Avg Retention: %{{y:.1f}}%<extra></extra>'
            }}];
            
            var layout = {{
                title: {{
                    text: 'Average Customer Retention by Month',
                    font: {{size: 20, color: '#2d3748', family: 'Arial Black'}}
                }},
                xaxis: {{
                    title: 'Months Since First Purchase',
                    showgrid: false,
                    titlefont: {{size: 14, color: '#2d3748'}}
                }},
                yaxis: {{
                    title: 'Average Retention Rate (%)',
                    gridcolor: '#e2e8f0',
                    range: [0, 100],
                    titlefont: {{size: 14, color: '#2d3748'}}
                }},
                margin: {{l: 80, r: 40, t: 80, b: 80}},
                paper_bgcolor: 'white',
                plot_bgcolor: '#fafafa',
                showlegend: false
            }};
            
            Plotly.newPlot('{chart_id}', data, layout, {{responsive: true}});
        </script>
        """
        return html
    
    except Exception as e:
        error_msg = f"""
        <div style="background: #fee2e2; border: 2px solid #dc2626; border-radius: 8px; padding: 20px; margin: 20px; color: #991b1b;">
            <h3>❌ Retention Summary Error</h3>
            <p><strong>Error:</strong> {str(e)}</p>
            <details style="margin-top: 10px;">
                <summary style="cursor: pointer;">Show details</summary>
                <pre style="background: white; padding: 10px; border-radius: 4px; margin-top: 10px; font-size: 11px; overflow-x: auto;">{traceback.format_exc()}</pre>
            </details>
        </div>
        """
        print(f"❌ Retention summary error: {str(e)}")
        traceback.print_exc()
        return error_msg

def create_top_products_chart():
    """Create top products bar chart"""
    if len(product_perf) == 0:
        return "<p style='text-align: center; color: #e53e3e;'>Data not available</p>"
    
    top_products = product_perf.nlargest(20, 'Total_Revenue')
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=top_products['Total_Revenue'],
        y=top_products['Description'],
        orientation='h',
        marker=dict(
            color='#764ba2',
            line=dict(color='#5a3985', width=1)
        ),
        hovertemplate='<b>%{y}</b><br>Revenue: £%{x:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='Top 20 Products by Revenue',
            font=dict(size=24, color='#2d3748', family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title='Revenue (£)',
        yaxis_title='',
        height=700,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        showlegend=False,
        font=dict(size=12),
        margin=dict(l=300, r=40, t=80, b=80),
        xaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickformat=',.0f'
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(size=10),
            autorange='reversed'
        )
    )
    
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id='products-chart')

def create_top_countries_chart():
    """Create top countries bar chart"""
    if len(country_perf) == 0:
        return "<p style='text-align: center; color: #e53e3e;'>Data not available</p>"
    
    top_countries = country_perf.nlargest(15, 'Total_Revenue')
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=top_countries['Country'],
        y=top_countries['Total_Revenue'],
        marker=dict(
            color='#f093fb',
            line=dict(color='#c471ed', width=1)
        ),
        hovertemplate='<b>%{x}</b><br>Revenue: £%{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='Top 15 Countries by Revenue',
            font=dict(size=24, color='#2d3748', family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title='Country',
        yaxis_title='Revenue (£)',
        height=600,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        showlegend=False,
        font=dict(size=12),
        margin=dict(l=80, r=40, t=80, b=120),
        xaxis=dict(
            showgrid=False,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickangle=-45
        ),
        yaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickformat=',.0f'
        )
    )
    
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id='countries-chart')

def create_customer_segments_chart():
    """Create customer segmentation bar chart"""
    if 'Customer_Segment' not in rfm_segments.columns:
        return "<p style='text-align: center; color: #e53e3e;'>Data not available</p>"
    
    segment_counts = rfm_segments['Customer_Segment'].value_counts().reset_index()
    segment_counts.columns = ['Customer_Segment', 'count']
    
    colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140']
    segment_colors = (colors * ((len(segment_counts) // len(colors)) + 1))[:len(segment_counts)]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=segment_counts['Customer_Segment'],
        y=segment_counts['count'],
        marker=dict(
            color=segment_colors,
            line=dict(color='white', width=2)
        ),
        hovertemplate='<b>%{x}</b><br>Customers: %{y:,}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='Customer Segmentation (RFM Analysis)',
            font=dict(size=24, color='#2d3748', family='Arial Black'),
            x=0.5,
            xanchor='center'
        ),
        xaxis_title='Customer Segment',
        yaxis_title='Number of Customers',
        height=600,
        plot_bgcolor='#fafafa',
        paper_bgcolor='white',
        showlegend=False,
        font=dict(size=12),
        margin=dict(l=80, r=40, t=80, b=120),
        xaxis=dict(
            showgrid=False,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickangle=-45
        ),
        yaxis=dict(
            gridcolor='#e2e8f0',
            showgrid=True,
            title_font=dict(size=14, color='#2d3748'),
            tickfont=dict(size=11),
            tickformat=','
        )
    )
    
    return fig.to_html(full_html=False, include_plotlyjs=False, div_id='segments-chart')

# ============================================================================
# PAGE GENERATION FUNCTIONS
# ============================================================================

def generate_home_page():
    """Generate home page with growth indicators"""
    print("🏠 Generating Home Page...")
    
    # Calculate metrics
    total_revenue = data_cleaned['TotalPrice'].sum() if 'TotalPrice' in data_cleaned.columns else 0
    total_orders = data_cleaned['InvoiceNo'].nunique() if 'InvoiceNo' in data_cleaned.columns else 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    unique_customers = data_cleaned['CustomerID'].nunique() if 'CustomerID' in data_cleaned.columns else 0
    
    # Calculate growth metrics
    growth_metrics = calculate_growth_metrics()
    
    # Create chart
    chart_html = create_monthly_revenue_chart(height=500)
    forecast_html = create_sales_forecast_chart()
    
    # Build content
    content = f"""
        {get_header()}
        {get_kpi_cards_with_growth(total_revenue, total_orders, avg_order_value, unique_customers, growth_metrics)}
        {get_navigation()}
        <div class="section-intro">
            <h2>📊 Revenue Performance Overview</h2>
            <p>Track monthly revenue trends and business performance</p>
        </div>
        <div class="chart-container">
            {chart_html}
        </div>
        <div class="section-intro" style="margin-top: 40px;">
            <h2>🔮 Revenue Forecast Scenarios</h2>
            <p>Projected revenue based on recent growth trends (Baseline, Optimistic, Conservative)</p>
        </div>
        <div class="chart-container">
            {forecast_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("E-Commerce Sales Dashboard", content)
    
    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Home page created with growth indicators!")

def generate_executive_summary_page():
    """Generate executive summary page with automated insights"""
    print("📊 Generating Executive Summary page...")
    
    # Generate insights
    insights = generate_executive_insights()
    insights_html = get_insights_cards(insights)
    
    # Calculate key metrics
    total_revenue = data_cleaned['TotalPrice'].sum() if 'TotalPrice' in data_cleaned.columns else 0
    total_customers = data_cleaned['CustomerID'].nunique()
    growth_metrics = calculate_growth_metrics()
    
    # Create retention summary chart
    retention_chart = create_retention_summary_chart()
    forecast_chart = create_sales_forecast_chart()
    
    # Quick stats
    quick_stats = f"""
    <div style="background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08); margin-bottom: 30px;">
        <h2 style="color: #2d3748; font-size: 24px; font-weight: 700; margin-bottom: 20px; text-align: center;">
            📈 Performance at a Glance
        </h2>
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; text-align: center;">
            <div>
                <div style="font-size: 14px; color: #718096; margin-bottom: 8px;">Total Revenue</div>
                <div style="font-size: 32px; font-weight: 700; color: #2d3748;">£{total_revenue:,.0f}</div>
                <div style="font-size: 13px; color: {'#10b981' if growth_metrics['revenue_mom'] > 0 else '#dc2626'}; font-weight: 600; margin-top: 5px;">
                    {'+' if growth_metrics['revenue_mom'] > 0 else ''}{growth_metrics['revenue_mom']:.1f}% MoM
                </div>
            </div>
            <div>
                <div style="font-size: 14px; color: #718096; margin-bottom: 8px;">Active Customers</div>
                <div style="font-size: 32px; font-weight: 700; color: #2d3748;">{total_customers:,}</div>
                <div style="font-size: 13px; color: #718096; margin-top: 5px;">Unique buyers</div>
            </div>
            <div>
                <div style="font-size: 14px; color: #718096; margin-bottom: 8px;">YoY Growth</div>
                <div style="font-size: 32px; font-weight: 700; color: {'#10b981' if growth_metrics['revenue_yoy'] > 0 else '#dc2626'};">
                    {'+' if growth_metrics['revenue_yoy'] > 0 else ''}{growth_metrics['revenue_yoy']:.1f}%
                </div>
                <div style="font-size: 13px; color: #718096; margin-top: 5px;">Year over year</div>
            </div>
        </div>
    </div>
    """
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>📊 Executive Summary</h2>
            <p style="color: #718096; font-size: 16px; margin-top: 10px;">
                AI-powered insights and recommendations for strategic decision making
            </p>
        </div>
        {quick_stats}
        <div class="section-intro">
            <h2>💡 Key Insights & Recommendations</h2>
            <p>Automated analysis of your business performance with actionable recommendations</p>
        </div>
        {insights_html}
        <div class="section-intro" style="margin-top: 50px;">
            <h2>🔮 Future Revenue Projection</h2>
            <p>Forecast based on historical growth trends</p>
        </div>
        <div class="chart-container">
            {forecast_chart}
        </div>
        <div class="section-intro" style="margin-top: 50px;">
            <h2>🔄 Customer Retention Performance</h2>
            <p>Understanding customer loyalty and repeat purchase behavior</p>
        </div>
        <div class="chart-container">
            {retention_chart}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Executive Summary - E-Commerce Dashboard", content)
    
    with open('docs/executive_summary.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Executive Summary page created!")

def generate_cohort_analysis_page():
    """Generate dedicated cohort analysis page"""
    print("🔄 Generating Cohort Analysis page...")
    
    cohort_heatmap = create_cohort_heatmap()
    retention_summary = create_retention_summary_chart()
    
    # Calculate retention insights
    try:
        retention_matrix = calculate_cohort_analysis()
        month_1_retention = retention_matrix.iloc[:, 1].mean()
        month_3_retention = retention_matrix.iloc[:, 3].mean() if len(retention_matrix.columns) > 3 else 0
        
        insights_text = f"""
        <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08); margin-bottom: 30px;">
            <h3 style="color: #2d3748; font-size: 20px; font-weight: 700; margin-bottom: 15px;">
                📊 Retention Insights
            </h3>
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                <div>
                    <p style="font-size: 14px; color: #718096; margin-bottom: 5px;">1-Month Retention Rate</p>
                    <p style="font-size: 28px; font-weight: 700; color: #2d3748;">{month_1_retention:.1f}%</p>
                    <p style="font-size: 13px; color: #718096;">Of customers return within 1 month</p>
                </div>
                <div>
                    <p style="font-size: 14px; color: #718096; margin-bottom: 5px;">3-Month Retention Rate</p>
                    <p style="font-size: 28px; font-weight: 700; color: #2d3748;">{month_3_retention:.1f}%</p>
                    <p style="font-size: 13px; color: #718096;">Of customers still active after 3 months</p>
                </div>
            </div>
            <div style="margin-top: 20px; padding: 15px; background: #f7fafc; border-radius: 8px; border-left: 4px solid #667eea;">
                <p style="font-size: 14px; color: #2d3748; margin: 0;">
                    <strong>💡 Recommendation:</strong> {
                        "Excellent retention! Focus on maintaining quality and service." if month_1_retention > 40
                        else "Implement win-back campaigns for customers after first purchase." if month_1_retention > 25
                        else "Critical: Launch aggressive retention program immediately."
                    }
                </p>
            </div>
        </div>
        """
    except:
        insights_text = ""
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>🔄 Customer Cohort Analysis</h2>
            <p style="color: #718096; font-size: 16px; margin-top: 10px;">
                Track customer retention and repeat purchase behavior over time
            </p>
        </div>
        {insights_text}
        <div class="chart-container">
            {retention_summary}
        </div>
        <div class="section-intro" style="margin-top: 40px;">
            <h2>🔥 Cohort Retention Heatmap</h2>
            <p>Darker colors indicate better retention. Track how each customer cohort behaves over time.</p>
        </div>
        <div class="chart-container">
            {cohort_heatmap}
        </div>
        <div style="background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08); margin-top: 30px;">
            <h3 style="color: #2d3748; font-size: 18px; font-weight: 700; margin-bottom: 15px;">
                📖 How to Read This Analysis
            </h3>
            <ul style="color: #4a5568; line-height: 1.8; padding-left: 20px;">
                <li><strong>Rows (Cohort Month):</strong> When customers made their first purchase</li>
                <li><strong>Columns (Months):</strong> How many months have passed since first purchase</li>
                <li><strong>Values:</strong> Percentage of customers who returned in that month</li>
                <li><strong>Month 0:</strong> Always 100% (first purchase month)</li>
                <li><strong>Green areas:</strong> Strong retention periods - replicate these conditions</li>
                <li><strong>Red areas:</strong> Weak retention - investigate what went wrong</li>
            </ul>
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Cohort Analysis - E-Commerce Dashboard", content)
    
    with open('docs/cohort_analysis.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Cohort Analysis page created!")

def generate_monthly_revenue_page():
    """Generate monthly revenue page"""
    print("📈 Generating Monthly Revenue page...")
    
    chart_html = create_monthly_revenue_chart(height=600)
    forecast_html = create_sales_forecast_chart()
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>📈 Monthly Revenue Analysis</h2>
        </div>
        <div class="chart-container">
            {chart_html}
        </div>
        <div class="section-intro" style="margin-top: 40px;">
            <h2>🔮 Revenue Forecast Scenarios</h2>
            <p>Projected revenue based on recent growth trends, with optimistic and conservative scenarios.</p>
        </div>
        <div class="chart-container">
            {forecast_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Monthly Revenue Analysis", content)
    
    with open('docs/monthly_revenue.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Monthly Revenue page created!")

def generate_top_products_page():
    """Generate top products page"""
    print("🏆 Generating Top Products page...")
    
    chart_html = create_top_products_chart()
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>🏆 Top Products Analysis</h2>
        </div>
        <div class="chart-container">
            {chart_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Top Products Analysis", content)
    
    with open('docs/top_products.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Top Products page created!")

def generate_top_countries_page():
    """Generate top countries page"""
    print("🌍 Generating Geographic Performance page...")
    
    chart_html = create_top_countries_chart()
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>🌍 Geographic Performance Analysis</h2>
        </div>
        <div class="chart-container">
            {chart_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Geographic Performance", content)
    
    with open('docs/top_countries.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Geographic Performance page created!")

def generate_customer_segments_page():
    """Generate customer segments page"""
    print("👥 Generating Customer Segments page...")
    
    chart_html = create_customer_segments_chart()
    
    # Add link to cohort analysis
    cohort_link = """
    <div style="text-align: center; margin-bottom: 30px;">
        <a href="cohort_analysis.html" style="text-decoration: none; 
                                              background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
                                              color: white; 
                                              padding: 15px 30px; 
                                              border-radius: 10px; 
                                              display: inline-block;
                                              font-weight: 600;
                                              font-size: 16px;
                                              box-shadow: 0 4px 15px rgba(67, 233, 123, 0.3);
                                              transition: all 0.3s ease;">
            🔄 View Detailed Cohort Analysis →
        </a>
    </div>
    """
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>👥 Customer Segmentation Analysis</h2>
        </div>
        {cohort_link}
        <div class="chart-container">
            {chart_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("Customer Segmentation", content)
    
    with open('docs/customer_segments.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Customer Segments page created!")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("E-COMMERCE SALES ANALYTICS DASHBOARD - ENHANCED VERSION")
    print("✨ New Features: Executive Summary | Growth Indicators | Cohort Analysis")
    print("="*80 + "\n")
    
    generate_home_page()
    generate_executive_summary_page()
    generate_cohort_analysis_page()
    generate_monthly_revenue_page()
    generate_top_products_page()
    generate_top_countries_page()
    generate_customer_segments_page()
    
    print("\n" + "="*80)
    print("🚀 All pages generated successfully!")
    print("📂 Location: docs/")
    print("🌐 Open docs/index.html to view")
    print("\n✨ NEW FEATURES:")
    print("   1. 📊 Executive Summary - AI-powered insights")
    print("   2. 📈 Growth Indicators - MoM & YoY metrics on KPIs")
    print("   3. 🔄 Cohort Analysis - Customer retention heatmap")
    print("="*80 + "\n")