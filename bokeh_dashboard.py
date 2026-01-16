"""
E-Commerce Sales Analysis - Professional Bokeh Dashboard
Clean, centered layout with working navigation
"""

from bokeh.plotting import figure, output_file, save
from bokeh.models import HoverTool, ColumnDataSource, Div
from bokeh.layouts import column, row
from bokeh.palettes import Category20_20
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
# GLOBAL STYLES
# ============================================================================

def create_global_styles():
    """Global CSS for perfect centering"""
    return Div(text="""
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            background-color: #f5f7fa;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            display: flex;
            justify-content: center;
            padding: 20px 0;
        }
        
        .bk-root {
            width: 1400px !important;
            margin: 0 !important;
            padding: 0 !important;
        }
    </style>
    """, width=1400, height=0)

# ============================================================================
# HEADER COMPONENT
# ============================================================================

def create_header():
    """Centered gradient header"""
    return Div(text="""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 50px 40px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
                margin-bottom: 35px;
                text-align: center;">
        <h1 style="margin: 0; 
                   font-size: 3em; 
                   font-weight: 700; 
                   letter-spacing: -1px;
                   color: white;">
            🛒 E-Commerce Sales Analytics
        </h1>
        <p style="margin: 20px 0 0 0; 
                  font-size: 1.3em; 
                  opacity: 0.95; 
                  font-weight: 300;
                  color: white;">
            Interactive insights from online retail data (2010-2011)
        </p>
    </div>
    """, width=1400)

# ============================================================================
# KPI CARDS
# ============================================================================

def create_kpi_cards(total_revenue, total_orders, avg_order_value, unique_customers):
    """4-column KPI cards grid"""
    return Div(text=f"""
    <style>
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
    </style>
    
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
    """, width=1400)

# ============================================================================
# NAVIGATION MENU - LARGER VERSION
# ============================================================================

def create_navigation_menu():
    """Large, prominent navigation menu"""
    return Div(text="""
    <style>
        .nav-container {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            background: #ffffff;
            padding: 30px;
            border-radius: 16px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            border: 1px solid #e2e8f0;
            margin-bottom: 40px;
        }
        
        .nav-card {
            text-decoration: none;
            background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
            padding: 35px 25px;
            border-radius: 12px;
            transition: all 0.3s ease;
            text-align: center;
            border: 2px solid #e2e8f0;
        }
        
        .nav-card:hover {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            transform: translateY(-5px);
            box-shadow: 0 12px 30px rgba(102, 126, 234, 0.4);
            border-color: transparent;
        }
        
        .nav-card:hover .nav-icon {
            transform: scale(1.2);
        }
        
        .nav-card:hover .nav-title,
        .nav-card:hover .nav-desc {
            color: white;
        }
        
        .nav-icon {
            font-size: 48px;
            margin-bottom: 15px;
            transition: all 0.3s ease;
            display: block;
        }
        
        .nav-title {
            font-size: 18px;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 8px;
            transition: all 0.3s ease;
        }
        
        .nav-desc {
            font-size: 13px;
            color: #718096;
            transition: all 0.3s ease;
        }
    </style>
    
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
    """, width=1400)

# ============================================================================
# SHOWCASE SECTION
# ============================================================================

def create_showcase_intro():
    """Introduction to the showcase chart"""
    return Div(text="""
    <div style="margin: 30px 0 25px 0; text-align: center;">
        <h2 style="color: #2d3748; font-size: 28px; font-weight: 700; margin-bottom: 10px;">
            📊 Revenue Performance Overview
        </h2>
        <p style="color: #718096; font-size: 16px;">
            Track monthly revenue trends across the entire data period
        </p>
    </div>
    """, width=1400)

# ============================================================================
# FOOTER
# ============================================================================

def create_footer():
    """Centered footer with links"""
    return Div(text="""
    <div style="margin-top: 60px;
                padding: 30px;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border-radius: 12px;
                text-align: center;
                border-top: 4px solid #667eea;">
        <p style="margin: 0 0 10px 0; color: #495057; font-size: 16px;">
            📊 <strong>E-Commerce Sales Analysis Dashboard</strong>
        </p>
        <p style="margin: 0; color: #6c757d; font-size: 14px;">
            Data Source: <a href="https://archive.ics.uci.edu/ml/datasets/online+retail" 
                           target="_blank" 
                           style="color: #667eea; text-decoration: none; font-weight: 600;">
                UCI ML Repository
            </a> | 
            GitHub: <a href="https://github.com/ggotua/E-Commerce-Sales-Analysis" 
                      target="_blank" 
                      style="color: #667eea; text-decoration: none; font-weight: 600;">
                ggotua/E-Commerce-Sales-Analysis
            </a>
        </p>
        <p style="margin: 10px 0 0 0; color: #6c757d; font-size: 13px;">
            Built with ❤️ using Bokeh | Last updated: 2024
        </p>
    </div>
    """, width=1400)

# ============================================================================
# BACK TO HOME LINK
# ============================================================================

def create_back_link():
    """Back to home navigation"""
    return Div(text="""
    <div style="margin-bottom: 25px;">
        <a href="index.html" style="text-decoration: none; 
                                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                    color: white; 
                                    padding: 15px 30px; 
                                    border-radius: 10px; 
                                    display: inline-block;
                                    font-weight: 600;
                                    font-size: 16px;
                                    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
                                    transition: all 0.3s ease;">
            ← Back to Dashboard Home
        </a>
    </div>
    <style>
        a:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
        }
    </style>
    """, width=1400)

# ============================================================================
# CHART CREATION FUNCTIONS
# ============================================================================

def apply_chart_styling(p):
    """Apply consistent styling to charts"""
    p.title.text_font_size = "18pt"
    p.title.text_color = "#2d3748"
    p.title.text_font_style = "bold"
    p.xaxis.axis_label_text_font_size = "13pt"
    p.xaxis.axis_label_text_font_style = "bold"
    p.yaxis.axis_label_text_font_size = "13pt"
    p.yaxis.axis_label_text_font_style = "bold"
    p.xaxis.major_label_text_font_size = "11pt"
    p.yaxis.major_label_text_font_size = "11pt"
    p.outline_line_color = "#e2e8f0"
    p.outline_line_width = 2
    return p

def create_monthly_revenue_chart(width=1400, height=500):
    """Monthly Revenue Trend Chart"""
    if 'Month' not in monthly_sales.columns or 'Revenue' not in monthly_sales.columns:
        return Div(text="<p style='color: #e53e3e; padding: 20px;'>Data not available</p>", width=width, height=height)
    
    source = ColumnDataSource(monthly_sales)
    
    p = figure(
        title="Monthly Revenue Trend",
        x_axis_type='datetime',
        width=width,
        height=height,
        tools="pan,wheel_zoom,box_zoom,reset,save",
        toolbar_location="above",
        background_fill_color="#fafafa",
        border_fill_color="#ffffff"
    )
    
    p.varea(x='Month', y1=0, y2='Revenue', source=source, alpha=0.15, color='#667eea')
    p.line('Month', 'Revenue', source=source, line_width=4, color='#667eea')
    p.scatter('Month', 'Revenue', source=source, size=10, color='#667eea', alpha=0.6)
    
    hover = HoverTool(tooltips=[("Month", "@Month{%F}"), ("Revenue", "£@Revenue{0,0.00}")], formatters={"@Month": "datetime"})
    p.add_tools(hover)
    
    p.xaxis.axis_label = "Month"
    p.yaxis.axis_label = "Revenue (£)"
    p.legend.visible = False
    
    return apply_chart_styling(p)

def create_top_products_chart():
    """Top 20 Products Chart"""
    if len(product_perf) == 0:
        return Div(text="<p style='color: #e53e3e; padding: 20px;'>Data not available</p>", width=1400, height=600)
    
    top_products = product_perf.nlargest(20, 'Total_Revenue')
    source = ColumnDataSource(top_products)
    
    p = figure(
        y_range=top_products['Description'].tolist()[::-1],
        title="Top 20 Products by Revenue",
        width=1400,
        height=700,
        tools="pan,wheel_zoom,reset,save",
        toolbar_location="above",
        background_fill_color="#fafafa",
        border_fill_color="#ffffff"
    )
    
    p.hbar(y='Description', right='Total_Revenue', source=source, height=0.7, color='#764ba2', alpha=0.85)
    
    hover = HoverTool(tooltips=[("Product", "@Description"), ("Revenue", "£@Total_Revenue{0,0.00}")])
    p.add_tools(hover)
    
    p.xaxis.axis_label = "Revenue (£)"
    p.ygrid.grid_line_color = None
    
    return apply_chart_styling(p)

def create_top_countries_chart():
    """Top 15 Countries Chart"""
    if len(country_perf) == 0:
        return Div(text="<p style='color: #e53e3e; padding: 20px;'>Data not available</p>", width=1400, height=600)
    
    top_countries = country_perf.nlargest(15, 'Total_Revenue')
    source = ColumnDataSource(top_countries)
    
    p = figure(
        x_range=top_countries['Country'].tolist(),
        title="Top 15 Countries by Revenue",
        width=1400,
        height=600,
        tools="pan,wheel_zoom,reset,save",
        toolbar_location="above",
        background_fill_color="#fafafa",
        border_fill_color="#ffffff"
    )
    
    p.vbar(x='Country', top='Total_Revenue', source=source, width=0.7, color='#f093fb', alpha=0.85)
    
    hover = HoverTool(tooltips=[("Country", "@Country"), ("Revenue", "£@Total_Revenue{0,0.00}")])
    p.add_tools(hover)
    
    p.xaxis.major_label_orientation = 0.8
    p.xaxis.axis_label = "Country"
    p.yaxis.axis_label = "Revenue (£)"
    p.xgrid.grid_line_color = None
    
    return apply_chart_styling(p)

def create_customer_segments_chart():
    """Customer Segmentation Chart"""
    if 'Customer_Segment' not in rfm_segments.columns:
        return Div(text="<p style='color: #e53e3e; padding: 20px;'>Data not available</p>", width=1400, height=600)
    
    segment_counts = rfm_segments['Customer_Segment'].value_counts().reset_index()
    segment_counts.columns = ['Customer_Segment', 'count']
    
    colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140']
    segment_counts['color'] = (colors * ((len(segment_counts) // len(colors)) + 1))[:len(segment_counts)]
    
    source = ColumnDataSource(segment_counts)
    
    p = figure(
        x_range=segment_counts['Customer_Segment'].tolist(),
        title="Customer Segmentation (RFM Analysis)",
        width=1400,
        height=600,
        tools="pan,wheel_zoom,reset,save",
        toolbar_location="above",
        background_fill_color="#fafafa",
        border_fill_color="#ffffff"
    )
    
    p.vbar(x='Customer_Segment', top='count', source=source, width=0.7, color='color', alpha=0.85, line_color='white', line_width=2)
    
    hover = HoverTool(tooltips=[("Segment", "@Customer_Segment"), ("Customers", "@count{0,0}")])
    p.add_tools(hover)
    
    p.xaxis.major_label_orientation = 0.8
    p.xaxis.axis_label = "Customer Segment"
    p.yaxis.axis_label = "Number of Customers"
    p.xgrid.grid_line_color = None
    
    return apply_chart_styling(p)

# ============================================================================
# PAGE GENERATION
# ============================================================================

def generate_home_page():
    """Generate home page with one showcase chart"""
    print("🏠 Generating Home Page...")
    
    # Calculate metrics
    total_revenue = data_cleaned['TotalPrice'].sum() if 'TotalPrice' in data_cleaned.columns else 0
    total_orders = data_cleaned['InvoiceNo'].nunique() if 'InvoiceNo' in data_cleaned.columns else 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    unique_customers = data_cleaned['CustomerID'].nunique() if 'CustomerID' in data_cleaned.columns else 0
    
    # Create components
    layout = column(
        create_global_styles(),
        create_header(),
        create_kpi_cards(total_revenue, total_orders, avg_order_value, unique_customers),
        create_navigation_menu(),
        create_showcase_intro(),
        create_monthly_revenue_chart(width=1400, height=500),
        create_footer()
    )
    
    output_file("docs/index.html", title="E-Commerce Sales Dashboard")
    save(layout)
    print("✅ Home page created!")

def generate_monthly_revenue_page():
    """Generate monthly revenue analysis page"""
    print("📈 Generating Monthly Revenue page...")
    
    layout = column(
        create_global_styles(),
        create_back_link(),
        create_header(),
        Div(text="<h2 style='text-align: center; color: #2d3748; font-size: 24px; margin-bottom: 30px;'>📈 Monthly Revenue Analysis</h2>", width=1400),
        create_monthly_revenue_chart(width=1400, height=600),
        create_footer()
    )
    
    output_file("docs/monthly_revenue.html", title="Monthly Revenue Analysis")
    save(layout)
    print("✅ Monthly Revenue page created!")

def generate_top_products_page():
    """Generate top products analysis page"""
    print("🏆 Generating Top Products page...")
    
    layout = column(
        create_global_styles(),
        create_back_link(),
        create_header(),
        Div(text="<h2 style='text-align: center; color: #2d3748; font-size: 24px; margin-bottom: 30px;'>🏆 Top Products Analysis</h2>", width=1400),
        create_top_products_chart(),
        create_footer()
    )
    
    output_file("docs/top_products.html", title="Top Products Analysis")
    save(layout)
    print("✅ Top Products page created!")

def generate_top_countries_page():
    """Generate geographic performance page"""
    print("🌍 Generating Geographic Performance page...")
    
    layout = column(
        create_global_styles(),
        create_back_link(),
        create_header(),
        Div(text="<h2 style='text-align: center; color: #2d3748; font-size: 24px; margin-bottom: 30px;'>🌍 Geographic Performance Analysis</h2>", width=1400),
        create_top_countries_chart(),
        create_footer()
    )
    
    output_file("docs/top_countries.html", title="Geographic Performance")
    save(layout)
    print("✅ Geographic Performance page created!")

def generate_customer_segments_page():
    """Generate customer segmentation page"""
    print("👥 Generating Customer Segments page...")
    
    layout = column(
        create_global_styles(),
        create_back_link(),
        create_header(),
        Div(text="<h2 style='text-align: center; color: #2d3748; font-size: 24px; margin-bottom: 30px;'>👥 Customer Segmentation Analysis</h2>", width=1400),
        create_customer_segments_chart(),
        create_footer()
    )
    
    output_file("docs/customer_segments.html", title="Customer Segmentation")
    save(layout)
    print("✅ Customer Segments page created!")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("E-COMMERCE SALES ANALYTICS DASHBOARD")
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
    print("="*80 + "\n")