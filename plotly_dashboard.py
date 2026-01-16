"""
E-Commerce Sales Analysis - Plotly Dashboard
Modern, interactive dashboard with Plotly visualizations
Deployable on GitHub Pages
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import os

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
# HTML TEMPLATE COMPONENTS
# ============================================================================

def get_html_template(title, content):
    """Main HTML template wrapper"""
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
            color: #48bb78;
            font-weight: 600;
        }}
        
        .nav-container {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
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
            padding: 35px 25px;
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
            font-size: 48px;
            margin-bottom: 15px;
            transition: all 0.3s ease;
            display: block;
        }}
        
        .nav-title {{
            font-size: 18px;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 8px;
            transition: all 0.3s ease;
        }}
        
        .nav-desc {{
            font-size: 13px;
            color: #718096;
            transition: all 0.3s ease;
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

def get_kpi_cards(total_revenue, total_orders, avg_order_value, unique_customers):
    """KPI cards component"""
    return f"""
    <div class="kpi-grid">
        <div class="kpi-card revenue">
            <div class="kpi-icon">💰</div>
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-value">£{total_revenue:,.0f}</div>
            <div class="kpi-change">↗ Year-over-year growth</div>
        </div>
        
        <div class="kpi-card orders">
            <div class="kpi-icon">📦</div>
            <div class="kpi-label">Total Orders</div>
            <div class="kpi-value">{total_orders:,}</div>
            <div class="kpi-change">↗ Increasing trend</div>
        </div>
        
        <div class="kpi-card avg-order">
            <div class="kpi-icon">💳</div>
            <div class="kpi-label">Avg Order Value</div>
            <div class="kpi-value">£{avg_order_value:.2f}</div>
            <div class="kpi-change">↗ Customer lifetime</div>
        </div>
        
        <div class="kpi-card customers">
            <div class="kpi-icon">👥</div>
            <div class="kpi-label">Unique Customers</div>
            <div class="kpi-value">{unique_customers:,}</div>
            <div class="kpi-change">↗ Growing base</div>
        </div>
    </div>
    """

def get_navigation():
    """Navigation menu component"""
    return """
    <div class="nav-container">
        <a href="monthly_revenue.html" class="nav-card">
            <span class="nav-icon">📈</span>
            <div class="nav-title">Monthly Revenue</div>
            <div class="nav-desc">Track revenue trends</div>
        </a>
        
        <a href="top_products.html" class="nav-card">
            <span class="nav-icon">🏆</span>
            <div class="nav-title">Top Products</div>
            <div class="nav-desc">Best selling items</div>
        </a>
        
        <a href="top_countries.html" class="nav-card">
            <span class="nav-icon">🌍</span>
            <div class="nav-title">Geographic Performance</div>
            <div class="nav-desc">Revenue by country</div>
        </a>
        
        <a href="customer_segments.html" class="nav-card">
            <span class="nav-icon">👥</span>
            <div class="nav-title">Customer Segments</div>
            <div class="nav-desc">RFM analysis</div>
        </a>
    </div>
    """

def get_footer():
    """Footer component"""
    return """
    <div class="footer">
        <p style="font-size: 16px; font-weight: 600;">📊 E-Commerce Sales Analysis Dashboard</p>
        <p style="font-size: 14px;">
            Data Source: <a href="https://archive.ics.uci.edu/ml/datasets/online+retail" target="_blank">UCI ML Repository</a> | 
            GitHub: <a href="https://github.com/ggotua/E-Commerce-Sales-Analysis" target="_blank">ggotua/E-Commerce-Sales-Analysis</a>
        </p>
        <p style="font-size: 13px; color: #6c757d;">Built with ❤️ using Plotly | Last updated: 2024</p>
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
# CHART CREATION FUNCTIONS
# ============================================================================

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
    """Generate home page"""
    print("🏠 Generating Home Page...")
    
    # Calculate metrics
    total_revenue = data_cleaned['TotalPrice'].sum() if 'TotalPrice' in data_cleaned.columns else 0
    total_orders = data_cleaned['InvoiceNo'].nunique() if 'InvoiceNo' in data_cleaned.columns else 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    unique_customers = data_cleaned['CustomerID'].nunique() if 'CustomerID' in data_cleaned.columns else 0
    
    # Create chart
    chart_html = create_monthly_revenue_chart(height=500)
    
    # Build content
    content = f"""
        {get_header()}
        {get_kpi_cards(total_revenue, total_orders, avg_order_value, unique_customers)}
        {get_navigation()}
        <div class="section-intro">
            <h2>📊 Revenue Performance Overview</h2>
            <p>Track monthly revenue trends across the entire data period</p>
        </div>
        <div class="chart-container">
            {chart_html}
        </div>
        {get_footer()}
    """
    
    html = get_html_template("E-Commerce Sales Dashboard", content)
    
    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✅ Home page created!")

def generate_monthly_revenue_page():
    """Generate monthly revenue page"""
    print("📈 Generating Monthly Revenue page...")
    
    chart_html = create_monthly_revenue_chart(height=600)
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>📈 Monthly Revenue Analysis</h2>
        </div>
        <div class="chart-container">
            {chart_html}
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
    
    content = f"""
        {get_back_link()}
        {get_header()}
        <div class="page-title">
            <h2>👥 Customer Segmentation Analysis</h2>
        </div>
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
    print("E-COMMERCE SALES ANALYTICS DASHBOARD - PLOTLY VERSION")
    print("Generating modern, interactive dashboard")
    print("="*80 + "\n")
    
    generate_home_page()
    generate_monthly_revenue_page()
    generate_top_products_page()
    generate_top_countries_page()
    generate_customer_segments_page()
    
    print("\n" + "="*80)
    print("🚀 All pages generated successfully!")
    print("📂 Location: docs/")
    print("🌐 Open docs/index.html to view")
    print("✨ Powered by Plotly - Modern & Interactive!")
    print("="*80 + "\n")