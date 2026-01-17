"""
Create Working Executive Summary Page with Retention Chart
"""

import pandas as pd
import numpy as np
import json

print("Loading data...")
data = pd.read_csv('data_cleaned.csv')
rfm = pd.read_csv('rfm_customer_segmentation.csv')
product_perf = pd.read_csv('product_performance.csv')
country_perf = pd.read_csv('country_performance.csv')
monthly_sales = pd.read_csv('monthly_sales_summary.csv')

data['InvoiceDate'] = pd.to_datetime(data['InvoiceDate'])
monthly_sales['Month'] = pd.to_datetime(monthly_sales['Month'])

print("Calculating cohort for retention chart...")
df = data[['CustomerID', 'InvoiceDate']].dropna()
df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M').dt.to_timestamp()
df['CohortMonth'] = df.groupby('CustomerID')['InvoiceMonth'].transform('min')
df['CohortIndex'] = ((df['InvoiceMonth'].dt.year - df['CohortMonth'].dt.year) * 12 + 
                      (df['InvoiceMonth'].dt.month - df['CohortMonth'].dt.month))

cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().reset_index()
cohort_data.rename(columns={'CustomerID': 'Count'}, inplace=True)
cohort_pivot = cohort_data.pivot_table(index='CohortMonth', columns='CohortIndex', values='Count')
retention = cohort_pivot.divide(cohort_pivot.iloc[:, 0], axis=0) * 100

# Average retention for chart
avg_retention = retention.mean(axis=0).tolist()
avg_labels = [f'Month {i}' for i in range(len(avg_retention))]

print("Calculating metrics...")
total_revenue = data['TotalPrice'].sum()
total_customers = data['CustomerID'].nunique()

# Growth metrics
monthly_sales_sorted = monthly_sales.sort_values('Month')
if len(monthly_sales_sorted) >= 2:
    revenue_mom = ((monthly_sales_sorted.iloc[-1]['Revenue'] - monthly_sales_sorted.iloc[-2]['Revenue']) / 
                   monthly_sales_sorted.iloc[-2]['Revenue'] * 100)
else:
    revenue_mom = 0

if len(monthly_sales_sorted) >= 13:
    revenue_yoy = ((monthly_sales_sorted.iloc[-1]['Revenue'] - monthly_sales_sorted.iloc[-13]['Revenue']) / 
                   monthly_sales_sorted.iloc[-13]['Revenue'] * 100)
else:
    revenue_yoy = 0

# Insights
repeat_customers = data.groupby('CustomerID')['InvoiceNo'].nunique()
repeat_rate = (repeat_customers > 1).sum() / len(repeat_customers) * 100

top_segment = rfm['Customer_Segment'].value_counts().index[0]
top_segment_count = rfm['Customer_Segment'].value_counts().iloc[0]

print("Creating HTML...")

html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Executive Summary - E-Commerce Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: #f8f9fa;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            text-align: center;
            margin-bottom: 40px;
            padding: 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 15px;
            color: white;
        }}
        h1 {{
            font-size: 42px;
            font-weight: 800;
            margin: 0 0 10px 0;
        }}
        .subtitle {{
            font-size: 18px;
            opacity: 0.95;
        }}
        .back-link {{
            display: inline-block;
            text-decoration: none;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border-radius: 10px;
            font-weight: 600;
            margin-bottom: 25px;
            transition: transform 0.3s;
        }}
        .back-link:hover {{
            transform: translateY(-2px);
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}
        .metric-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            text-align: center;
        }}
        .metric-label {{
            font-size: 14px;
            color: #718096;
            margin-bottom: 8px;
        }}
        .metric-value {{
            font-size: 32px;
            font-weight: 700;
            color: #2d3748;
        }}
        .metric-change {{
            font-size: 13px;
            font-weight: 600;
            margin-top: 5px;
        }}
        .positive {{ color: #10b981; }}
        .negative {{ color: #dc2626; }}
        
        .insights-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        .insight-card {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            border-left: 5px solid #667eea;
        }}
        .insight-header {{
            display: flex;
            align-items: center;
            margin-bottom: 12px;
        }}
        .insight-icon {{
            font-size: 28px;
            margin-right: 12px;
        }}
        .insight-title {{
            font-size: 16px;
            font-weight: 700;
            color: #1f2937;
        }}
        .insight-description {{
            font-size: 14px;
            color: #4b5563;
            margin-bottom: 12px;
        }}
        .insight-action {{
            font-size: 13px;
            color: #6366f1;
            background: #eef2ff;
            padding: 8px 12px;
            border-radius: 6px;
            font-weight: 600;
        }}
        .chart-container {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            margin-top: 30px;
        }}
        h2 {{
            color: #2d3748;
            font-size: 24px;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div style="text-align: center; margin-bottom: 25px;">
            <a href="index.html" class="back-link">← Back to Dashboard Home</a>
        </div>
        
        <div class="header">
            <h1>🛒 E-Commerce Sales Analytics</h1>
            <p class="subtitle">Interactive insights from online retail data (2010-2011)</p>
        </div>
        
        <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="color: #2d3748;">📊 Executive Summary</h1>
            <p style="color: #718096; font-size: 16px;">AI-powered insights and recommendations for strategic decision making</p>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label">Total Revenue</div>
                <div class="metric-value">£{total_revenue:,.0f}</div>
                <div class="metric-change {'positive' if revenue_mom > 0 else 'negative'}">
                    {'+' if revenue_mom > 0 else ''}{revenue_mom:.1f}% MoM
                </div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Active Customers</div>
                <div class="metric-value">{total_customers:,}</div>
                <div class="metric-change" style="color: #718096;">Unique buyers</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">YoY Growth</div>
                <div class="metric-value {'positive' if revenue_yoy > 0 else 'negative'}">
                    {'+' if revenue_yoy > 0 else ''}{revenue_yoy:.1f}%
                </div>
                <div class="metric-change" style="color: #718096;">Year over year</div>
            </div>
        </div>
        
        <h2 style="margin-top: 50px; text-align: center;">💡 Key Insights & Recommendations</h2>
        
        <div class="insights-grid">
            <div class="insight-card">
                <div class="insight-header">
                    <span class="insight-icon">👥</span>
                    <div class="insight-title">Largest Customer Segment: {top_segment}</div>
                </div>
                <p class="insight-description">{top_segment_count:,} customers in this segment</p>
                <div class="insight-action">💡 Action: Tailor marketing campaigns to this segment</div>
            </div>
            
            <div class="insight-card">
                <div class="insight-header">
                    <span class="insight-icon">{'🔄' if repeat_rate > 30 else '⚠️'}</span>
                    <div class="insight-title">{'Strong Customer Retention' if repeat_rate > 30 else 'Low Repeat Purchase Rate'}</div>
                </div>
                <p class="insight-description">{repeat_rate:.1f}% of customers made repeat purchases</p>
                <div class="insight-action">💡 Action: {'Implement loyalty program to boost further' if repeat_rate > 30 else 'Urgent: Implement retention campaigns'}</div>
            </div>
        </div>
        
        <h2 style="margin-top: 50px; text-align: center;">🔄 Customer Retention Performance</h2>
        <p style="text-align: center; color: #718096; margin-bottom: 20px;">Understanding customer loyalty and repeat purchase behavior</p>
        
        <div class="chart-container">
            <div id="retention-chart"></div>
        </div>
        
        <div style="margin-top: 60px; padding: 30px; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); border-radius: 12px; text-align: center; border-top: 4px solid #667eea;">
            <p style="font-size: 16px; font-weight: 600; margin: 10px 0; color: #495057;">📊 E-Commerce Sales Analysis Dashboard</p>
            <p style="font-size: 14px; margin: 10px 0; color: #495057;">
                Data Source: <a href="https://archive.ics.uci.edu/ml/datasets/online+retail" target="_blank" style="color: #667eea; text-decoration: none; font-weight: 600;">UCI ML Repository</a> | 
                GitHub: <a href="https://github.com/ggotua/E-Commerce-Sales-Analysis" target="_blank" style="color: #667eea; text-decoration: none; font-weight: 600;">ggotua/E-Commerce-Sales-Analysis</a>
            </p>
            <p style="font-size: 13px; color: #6c757d; margin: 10px 0;">Built with ❤️ using Plotly | Enhanced with AI Analytics</p>
        </div>
    </div>
    
    <script>
        // Retention bar chart - MANUALLY EMBEDDED
        var retentionData = [{{
            type: 'bar',
            x: {json.dumps(avg_labels)},
            y: {json.dumps(avg_retention)},
            text: {json.dumps([f'{v:.1f}%' for v in avg_retention])},
            textposition: 'outside',
            marker: {{
                color: {json.dumps(avg_retention)},
                colorscale: [
                    [0, '#fee2e2'],
                    [0.5, '#fde68a'],
                    [1, '#6ee7b7']
                ],
                line: {{color: 'white', width: 2}}
            }},
            hovertemplate: '%{{x}}<br>Avg Retention: %{{y:.1f}}%<extra></extra>'
        }}];
        
        var retentionLayout = {{
            title: 'Average Customer Retention by Month',
            xaxis: {{
                title: 'Months Since First Purchase',
                titlefont: {{size: 14, color: '#2d3748'}},
                tickfont: {{size: 11}},
                showgrid: false
            }},
            yaxis: {{
                title: 'Average Retention Rate (%)',
                titlefont: {{size: 14, color: '#2d3748'}},
                tickfont: {{size: 11}},
                range: [0, 100],
                gridcolor: '#e2e8f0',
                showgrid: true
            }},
            height: 400,
            plot_bgcolor: '#fafafa',
            paper_bgcolor: 'white',
            showlegend: false,
            margin: {{l: 80, r: 40, t: 80, b: 80}}
        }};
        
        Plotly.newPlot('retention-chart', retentionData, retentionLayout, {{responsive: true}});
        
        console.log('✅ Executive summary loaded!');
        console.log('Retention data:', {json.dumps(avg_retention)});
    </script>
</body>
</html>
"""

with open('executive_summary_WORKING.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f"\n✅ SUCCESS!")
print(f"   Created: executive_summary_WORKING.html")
print(f"\n👉 Move this to docs/executive_summary.html to replace the old one")
