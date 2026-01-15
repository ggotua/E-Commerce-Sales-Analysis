"""
E-Commerce Sales Analysis - Interactive Bokeh Dashboard
Generates a static HTML dashboard for GitHub Pages deployment
"""

from bokeh.plotting import figure, output_file, save
from bokeh.models import HoverTool, ColumnDataSource, Div, Panel, Tabs
from bokeh.layouts import column, row
from bokeh.palettes import Category20_20
import pandas as pd
import os
import numpy as np

# Load all your CSV files
print("📊 Loading data...")
data_cleaned = pd.read_csv('data_cleaned.csv', low_memory=False)
product_perf = pd.read_csv('product_performance.csv')
country_perf = pd.read_csv('country_performance.csv')
monthly_sales = pd.read_csv('monthly_sales_summary.csv')
rfm_segments = pd.read_csv('rfm_customer_segmentation.csv')

print("✅ Data loaded successfully!")

# Convert date columns if needed
if 'InvoiceDate' in data_cleaned.columns:
    data_cleaned['InvoiceDate'] = pd.to_datetime(data_cleaned['InvoiceDate'])
if 'Month' in monthly_sales.columns:
    monthly_sales['Month'] = pd.to_datetime(monthly_sales['Month'])

# === DASHBOARD HEADER ===
header = Div(text="""
<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            padding: 30px; 
            border-radius: 10px; 
            margin-bottom: 30px;">
    <h1 style="color: white; margin: 0;">🛒 E-Commerce Sales Analytics Dashboard</h1>
    <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 18px;">
        Interactive analysis of online retail data
    </p>
</div>
""", width=1400)

# === KPI SUMMARY CARDS ===
total_revenue = data_cleaned['TotalPrice'].sum() if 'TotalPrice' in data_cleaned.columns else 0
total_orders = len(data_cleaned)
avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
unique_customers = data_cleaned['CustomerID'].nunique() if 'CustomerID' in data_cleaned.columns else 0

kpi_cards = Div(text=f"""
<div style="display: flex; gap: 20px; margin-bottom: 30px;">
    <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #667eea;">
        <h3 style="margin: 0; color: #667eea;">Total Revenue</h3>
        <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">${total_revenue:,.0f}</p>
    </div>
    <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #764ba2;">
        <h3 style="margin: 0; color: #764ba2;">Total Orders</h3>
        <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{total_orders:,}</p>
    </div>
    <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #f093fb;">
        <h3 style="margin: 0; color: #f093fb;">Avg Order Value</h3>
        <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">${avg_order_value:.2f}</p>
    </div>
    <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #4facfe;">
        <h3 style="margin: 0; color: #4facfe;">Unique Customers</h3>
        <p style="font-size: 32px; font-weight: bold; margin: 10px 0 0 0;">{unique_customers:,}</p>
    </div>
</div>
""", width=1400)

# === CHART 1: Monthly Revenue Trend ===
if 'Month' in monthly_sales.columns and 'Revenue' in monthly_sales.columns:
    source_monthly = ColumnDataSource(monthly_sales)
    
    p1 = figure(title="📈 Monthly Revenue Trend", 
                x_axis_type='datetime',
                width=700, height=400,
                tools="pan,wheel_zoom,box_zoom,reset,save",
                toolbar_location="above")
    
    p1.line('Month', 'Revenue', source=source_monthly, 
            line_width=3, color='#667eea', legend_label='Revenue')
    p1.scatter('Month', 'Revenue', source=source_monthly, 
              size=8, color='#667eea', alpha=0.5)
    
    p1.add_tools(HoverTool(tooltips=[
        ("Month", "@Month{%F}"),
        ("Revenue", "$@Revenue{0,0}")
    ], formatters={"@Month": "datetime"}))
    
    p1.xaxis.axis_label = "Month"
    p1.yaxis.axis_label = "Revenue ($)"
    p1.legend.location = "top_left"
else:
    p1 = Div(text="<p>Monthly sales data not available</p>")

# === CHART 2: Top 10 Products by Revenue ===
if len(product_perf) > 0:
    top_products = product_perf.nlargest(10, 'Total_Revenue')
    source_products = ColumnDataSource(top_products)
    
    p2 = figure(y_range=top_products['Description'].tolist()[::-1],
                title="🏆 Top 10 Products by Revenue",
                width=700, height=400,
                tools="pan,wheel_zoom,reset,save",
                toolbar_location="above")
    
    p2.hbar(y='Description', right='Total_Revenue', source=source_products,
            height=0.7, color='#764ba2', alpha=0.8)
    
    p2.add_tools(HoverTool(tooltips=[
        ("Product", "@Description"),
        ("Revenue", "$@Total_Revenue{0,0}"),
        ("Units Sold", "@Total_Quantity{0,0}")
    ]))
    
    p2.xaxis.axis_label = "Revenue ($)"
    p2.yaxis.axis_label = "Product"
else:
    p2 = Div(text="<p>Product performance data not available</p>")

# === CHART 3: Top 10 Countries by Revenue ===
if len(country_perf) > 0:
    top_countries = country_perf.nlargest(10, 'Total_Revenue')
    source_countries = ColumnDataSource(top_countries)
    
    p3 = figure(x_range=top_countries['Country'].tolist(),
                title="🌍 Top 10 Countries by Revenue",
                width=700, height=400,
                tools="pan,wheel_zoom,reset,save",
                toolbar_location="above")
    
    p3.vbar(x='Country', top='Total_Revenue', source=source_countries,
            width=0.7, color='#f093fb', alpha=0.8)
    
    p3.add_tools(HoverTool(tooltips=[
        ("Country", "@Country"),
        ("Revenue", "$@Total_Revenue{0,0}"),
        ("Orders", "@Total_Orders{0,0}")
    ]))
    
    p3.xaxis.major_label_orientation = 0.8
    p3.xaxis.axis_label = "Country"
    p3.yaxis.axis_label = "Revenue ($)"
else:
    p3 = Div(text="<p>Country performance data not available</p>")

# === CHART 4: RFM Customer Segmentation ===
if 'Customer_Segment' in rfm_segments.columns:
    segment_counts = rfm_segments['Customer_Segment'].value_counts().reset_index()
    segment_counts.columns = ['Customer_Segment', 'count']
    segment_counts['color'] = (Category20_20 * ((len(segment_counts) // 20) + 1))[:len(segment_counts)]
    source_rfm = ColumnDataSource(segment_counts)
    
    p4 = figure(x_range=segment_counts['Customer_Segment'].tolist(),
                title="👥 Customer Segmentation (RFM Analysis)",
                width=700, height=400,
                tools="pan,wheel_zoom,reset,save",
                toolbar_location="above")
    
    p4.vbar(x='Customer_Segment', top='count', source=source_rfm,
            width=0.7, color='color', alpha=0.8)
    
    p4.add_tools(HoverTool(tooltips=[
        ("Segment", "@Customer_Segment"),
        ("Customers", "@count{0,0}")
    ]))
    
    p4.xaxis.major_label_orientation = 0.8
    p4.xaxis.axis_label = "Customer Segment"
    p4.yaxis.axis_label = "Number of Customers"
else:
    p4 = Div(text="<p>RFM segmentation data not available</p>")

# === FOOTER ===
footer = Div(text="""
<div style="margin-top: 40px; padding: 20px; background: #f8f9fa; border-radius: 8px; text-align: center;">
    <p style="margin: 0; color: #6c757d;">
        📊 E-Commerce Sales Analysis Dashboard | 
        Data Source: <a href="https://archive.ics.uci.edu/ml/datasets/online+retail" target="_blank">UCI ML Repository</a> | 
        GitHub: <a href="https://github.com/ggotua/E-Commerce-Sales-Analysis" target="_blank">ggotua/E-Commerce-Sales-Analysis</a>
    </p>
</div>
""", width=1400)

# === ASSEMBLE LAYOUT ===
layout = column(
    header,
    kpi_cards,
    row(p1, p2),
    row(p3, p4),
    footer
)

# === SAVE TO HTML ===
print("💾 Generating dashboard HTML...")
if not os.path.exists('docs'):
    os.makedirs('docs')
output_file("docs/index.html", title="E-Commerce Sales Dashboard")
save(layout)

print("✅ Dashboard created successfully!")
print("📁 File saved to: docs/index.html")
print("🚀 Ready to deploy to GitHub Pages!")