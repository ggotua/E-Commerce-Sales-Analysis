"""
Chart Generation Diagnostic
This will show EXACTLY what's happening when creating the cohort charts
"""

import plotly.graph_objects as go
import pandas as pd
import numpy as np

print("="*80)
print("COHORT CHART GENERATION DIAGNOSTIC")
print("="*80)

# Load data
print("\n📊 Loading data...")
data_cleaned = pd.read_csv('data_cleaned.csv', low_memory=False)
data_cleaned['InvoiceDate'] = pd.to_datetime(data_cleaned['InvoiceDate'], errors='coerce')
print(f"   ✅ Loaded: {len(data_cleaned):,} rows")

# Run cohort analysis
print("\n🔍 Running cohort analysis...")
df = data_cleaned[['CustomerID', 'InvoiceDate', 'TotalPrice']].copy()
df = df.dropna(subset=['CustomerID', 'InvoiceDate'])
print(f"   Valid rows: {len(df):,}")

df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M').dt.to_timestamp()
df['CohortMonth'] = df.groupby('CustomerID')['InvoiceMonth'].transform('min')

years_diff = df['InvoiceMonth'].dt.year - df['CohortMonth'].dt.year
months_diff = df['InvoiceMonth'].dt.month - df['CohortMonth'].dt.month
df['CohortIndex'] = years_diff * 12 + months_diff

cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().reset_index()
cohort_data.rename(columns={'CustomerID': 'CustomerCount'}, inplace=True)

cohort_pivot = cohort_data.pivot_table(
    index='CohortMonth',
    columns='CohortIndex',
    values='CustomerCount'
)

cohort_size = cohort_pivot.iloc[:, 0]
retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
retention_matrix.index = retention_matrix.index.strftime('%Y-%m')

print(f"   ✅ Cohort matrix created: {retention_matrix.shape}")
print(f"\nRetention matrix preview:")
print(retention_matrix.iloc[:5, :5])

# Test 1: Create the heatmap
print("\n" + "="*80)
print("TEST 1: Creating Cohort Heatmap")
print("="*80)

try:
    z_data = retention_matrix.values
    x_labels = [f'Month {i}' for i in range(len(retention_matrix.columns))]
    y_labels = [str(idx) for idx in retention_matrix.index]
    
    print(f"   Z-data shape: {z_data.shape}")
    print(f"   X-labels: {len(x_labels)} items")
    print(f"   Y-labels: {len(y_labels)} items")
    print(f"   Z-data sample:\n{z_data[:3, :3]}")
    
    fig = go.Figure(data=go.Heatmap(
        z=z_data,
        x=x_labels,
        y=y_labels,
        colorscale=[
            [0, '#fee2e2'],
            [0.25, '#fde68a'],
            [0.5, '#bfdbfe'],
            [0.75, '#a7f3d0'],
            [1, '#6ee7b7']
        ],
        text=np.round(z_data, 1),
        texttemplate='%{text}%',
        textfont={"size": 10},
        colorbar=dict(title="Retention %"),
        hovertemplate='Cohort: %{y}<br>Month: %{x}<br>Retention: %{z:.1f}%<extra></extra>'
    ))
    
    fig.update_layout(
        title='Customer Cohort Retention Analysis',
        xaxis_title='Months Since First Purchase',
        yaxis_title='Cohort (First Purchase Month)',
        height=600,
        width=1000
    )
    
    print(f"   ✅ Figure created successfully")
    print(f"   Figure has data: {len(fig.data)} trace(s)")
    
    # Convert to HTML
    html_string = fig.to_html(full_html=False, include_plotlyjs='cdn', div_id='cohort-chart')
    
    print(f"   ✅ HTML generated: {len(html_string)} characters")
    print(f"\n   First 500 chars of HTML:")
    print(f"   {html_string[:500]}")
    
    # Check if HTML contains actual data
    if 'z":[[' in html_string or 'z":[' in html_string:
        print(f"   ✅ HTML contains z-data (the heatmap values)")
    else:
        print(f"   ❌ WARNING: HTML does not contain z-data!")
    
    # Save test file
    test_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Cohort Heatmap Test</title>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
</head>
<body>
    <h1>Cohort Heatmap Test</h1>
    <p>If you see a colorful heatmap below, the chart generation is working!</p>
    {html_string}
</body>
</html>
"""
    
    with open('test_cohort_heatmap.html', 'w', encoding='utf-8') as f:
        f.write(test_html)
    
    print(f"\n   ✅ Test file saved: test_cohort_heatmap.html")
    print(f"   👉 OPEN THIS FILE IN YOUR BROWSER!")
    
except Exception as e:
    print(f"\n   ❌ ERROR creating heatmap: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Create retention summary bar chart
print("\n" + "="*80)
print("TEST 2: Creating Retention Summary Bar Chart")
print("="*80)

try:
    avg_retention = retention_matrix.mean(axis=0)
    
    print(f"   Average retention values: {len(avg_retention)} months")
    print(f"   Values: {avg_retention.values}")
    
    fig2 = go.Figure()
    
    fig2.add_trace(go.Bar(
        x=[f'Month {i}' for i in range(len(avg_retention))],
        y=avg_retention.values,
        marker=dict(
            color=avg_retention.values,
            colorscale='Viridis',
            line=dict(color='white', width=2)
        ),
        text=[f'{val:.1f}%' for val in avg_retention.values],
        textposition='outside'
    ))
    
    fig2.update_layout(
        title='Average Customer Retention by Month',
        xaxis_title='Months Since First Purchase',
        yaxis_title='Average Retention Rate (%)',
        height=400,
        width=1000,
        showlegend=False
    )
    
    print(f"   ✅ Figure created successfully")
    print(f"   Figure has data: {len(fig2.data)} trace(s)")
    
    html_string2 = fig2.to_html(full_html=False, include_plotlyjs='cdn', div_id='retention-chart')
    
    print(f"   ✅ HTML generated: {len(html_string2)} characters")
    
    # Check if HTML contains data
    if 'y":[' in html_string2:
        print(f"   ✅ HTML contains y-data (the bar values)")
    else:
        print(f"   ❌ WARNING: HTML does not contain y-data!")
    
    # Save test file
    test_html2 = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Retention Bar Chart Test</title>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
</head>
<body>
    <h1>Retention Bar Chart Test</h1>
    <p>If you see colorful bars below, the chart generation is working!</p>
    {html_string2}
</body>
</html>
"""
    
    with open('test_retention_bars.html', 'w', encoding='utf-8') as f:
        f.write(test_html2)
    
    print(f"\n   ✅ Test file saved: test_retention_bars.html")
    print(f"   👉 OPEN THIS FILE IN YOUR BROWSER!")
    
except Exception as e:
    print(f"\n   ❌ ERROR creating bar chart: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Check what the original dashboard functions return
print("\n" + "="*80)
print("TEST 3: What does to_html() with include_plotlyjs=False return?")
print("="*80)

try:
    # This is what your original dashboard uses
    html_no_plotly = fig.to_html(full_html=False, include_plotlyjs=False, div_id='cohort-chart')
    
    print(f"   HTML length: {len(html_no_plotly)} characters")
    print(f"   First 300 chars:")
    print(f"   {html_no_plotly[:300]}")
    
    if 'z":[[' in html_no_plotly or 'z":[' in html_no_plotly:
        print(f"   ✅ HTML contains data even without plotlyjs")
    else:
        print(f"   ❌ WARNING: No data in HTML!")
        
    # Test if it's just a div placeholder
    if html_no_plotly.strip().startswith('<div') and len(html_no_plotly) < 500:
        print(f"   ⚠️  HTML is very short - might be just a placeholder div")
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")

print("\n" + "="*80)
print("DIAGNOSTIC SUMMARY")
print("="*80)
print("\n📋 Action Items:")
print("   1. Open test_cohort_heatmap.html in your browser")
print("   2. Open test_retention_bars.html in your browser")
print("   3. Do you see the charts?")
print("      - YES → Chart generation works, problem is in dashboard HTML assembly")
print("      - NO → There's a Plotly or browser issue")
print("\n   4. Share what you see (or don't see) in those test files")
print("="*80)
