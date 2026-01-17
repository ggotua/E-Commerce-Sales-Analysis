"""
WORKING Cohort Dashboard - Manual Data Embedding
"""

import plotly.graph_objects as go
import pandas as pd
import numpy as np
import json

print("Loading data...")
data = pd.read_csv('data_cleaned.csv')
data['InvoiceDate'] = pd.to_datetime(data['InvoiceDate'])

print("Calculating cohort...")
df = data[['CustomerID', 'InvoiceDate']].dropna()
df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M').dt.to_timestamp()
df['CohortMonth'] = df.groupby('CustomerID')['InvoiceMonth'].transform('min')
df['CohortIndex'] = ((df['InvoiceMonth'].dt.year - df['CohortMonth'].dt.year) * 12 + 
                      (df['InvoiceMonth'].dt.month - df['CohortMonth'].dt.month))

cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().reset_index()
cohort_data.rename(columns={'CustomerID': 'Count'}, inplace=True)
cohort_pivot = cohort_data.pivot_table(index='CohortMonth', columns='CohortIndex', values='Count')
retention = cohort_pivot.divide(cohort_pivot.iloc[:, 0], axis=0) * 100

print(f"Cohort matrix: {retention.shape}")

# Prepare data for JavaScript
z_data = retention.values.tolist()
x_labels = [f'Month {i}' for i in range(len(retention.columns))]
y_labels = retention.index.strftime('%Y-%m').tolist()
text_data = np.round(retention.values, 1).tolist()

# Average retention
avg_retention = retention.mean(axis=0).tolist()
avg_labels = [f'Month {i}' for i in range(len(avg_retention))]

print("Creating HTML with embedded data...")

html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Cohort Analysis - Working Version</title>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            max-width: 1400px;
            margin: 40px auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }}
        .container {{
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        h1 {{
            color: #2d3748;
            text-align: center;
            margin-bottom: 30px;
        }}
        .chart {{
            background: white;
            padding: 20px;
            margin: 30px 0;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}
        .metric {{
            background: #f7fafc;
            padding: 20px;
            border-radius: 10px;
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
    </style>
</head>
<body>
    <div class="container">
        <h1>🔄 Customer Cohort Analysis</h1>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-label">Total Customers</div>
                <div class="metric-value">{df['CustomerID'].nunique():,}</div>
            </div>
            <div class="metric">
                <div class="metric-label">Month-1 Retention</div>
                <div class="metric-value">{avg_retention[1]:.1f}%</div>
            </div>
            <div class="metric">
                <div class="metric-label">Cohorts Analyzed</div>
                <div class="metric-value">{len(retention)}</div>
            </div>
        </div>
        
        <div class="chart">
            <h2 style="color: #2d3748; margin-bottom: 20px;">Retention Heatmap</h2>
            <div id="heatmap"></div>
        </div>
        
        <div class="chart">
            <h2 style="color: #2d3748; margin-bottom: 20px;">Average Retention by Month</h2>
            <div id="bar-chart"></div>
        </div>
        
        <div style="text-align: center; margin-top: 40px; color: #718096; font-size: 14px;">
            <p>Data: {len(df):,} transactions from {len(retention)} monthly cohorts</p>
        </div>
    </div>
    
    <script>
        // Heatmap data - MANUALLY EMBEDDED
        var heatmapData = [{{
            type: 'heatmap',
            z: {json.dumps(z_data)},
            x: {json.dumps(x_labels)},
            y: {json.dumps(y_labels)},
            text: {json.dumps(text_data)},
            texttemplate: '%{{text}}%',
            textfont: {{size: 10}},
            colorscale: [
                [0, '#fee2e2'],
                [0.25, '#fde68a'],
                [0.5, '#bfdbfe'],
                [0.75, '#a7f3d0'],
                [1, '#6ee7b7']
            ],
            colorbar: {{title: 'Retention %'}},
            hovertemplate: 'Cohort: %{{y}}<br>Month: %{{x}}<br>Retention: %{{z:.1f}}%<extra></extra>'
        }}];
        
        var heatmapLayout = {{
            title: 'Customer Cohort Retention Matrix',
            xaxis: {{
                title: 'Months Since First Purchase',
                titlefont: {{size: 14}}
            }},
            yaxis: {{
                title: 'Cohort (First Purchase Month)',
                titlefont: {{size: 14}},
                autorange: 'reversed'
            }},
            height: 600,
            margin: {{l: 120, r: 40, t: 80, b: 80}}
        }};
        
        Plotly.newPlot('heatmap', heatmapData, heatmapLayout, {{responsive: true}});
        
        // Bar chart data - MANUALLY EMBEDDED
        var barData = [{{
            type: 'bar',
            x: {json.dumps(avg_labels)},
            y: {json.dumps(avg_retention)},
            text: {json.dumps([f'{v:.1f}%' for v in avg_retention])},
            textposition: 'outside',
            marker: {{
                color: {json.dumps(avg_retention)},
                colorscale: 'Viridis',
                line: {{color: 'white', width: 2}}
            }},
            hovertemplate: '%{{x}}<br>Avg Retention: %{{y:.1f}}%<extra></extra>'
        }}];
        
        var barLayout = {{
            title: 'Average Customer Retention Over Time',
            xaxis: {{
                title: 'Months Since First Purchase',
                titlefont: {{size: 14}}
            }},
            yaxis: {{
                title: 'Average Retention Rate (%)',
                titlefont: {{size: 14}},
                range: [0, 100]
            }},
            height: 400,
            showlegend: false,
            margin: {{l: 80, r: 40, t: 80, b: 80}}
        }};
        
        Plotly.newPlot('bar-chart', barData, barLayout, {{responsive: true}});
        
        console.log('✅ Charts rendered successfully!');
    </script>
</body>
</html>
"""

with open('cohort_WORKING.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f"\n✅ SUCCESS!")
print(f"   Created: cohort_WORKING.html")
print(f"\n👉 OPEN cohort_WORKING.html in your browser NOW!")