"""
Chart Generation Diagnostic
Run this to generate test_cohort_heatmap.html and test_retention_bars.html
"""

import plotly.graph_objects as go
import pandas as pd
import numpy as np
import os

print("="*80)
print("COHORT CHART GENERATION DIAGNOSTIC")
print("="*80)

# Load data
print("\n📊 Loading data...")
try:
    data_cleaned = pd.read_csv('data_cleaned.csv', low_memory=False)
    data_cleaned['InvoiceDate'] = pd.to_datetime(data_cleaned['InvoiceDate'], errors='coerce')
    print(f"   ✅ Loaded: {len(data_cleaned):,} rows")
except Exception as e:
    print(f"   ❌ Error loading data: {e}")
    exit()

# Run cohort analysis logic
print("\n🔍 Running cohort analysis logic...")
df = data_cleaned[['CustomerID', 'InvoiceDate']].copy()
df = df.dropna()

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
retention_matrix = retention_matrix.fillna(0) # Fill NaNs

print(f"   ✅ Cohort matrix shape: {retention_matrix.shape}")

# TEST 1: Heatmap
print("\n🧪 Generating test_cohort_heatmap.html...")
z_data = retention_matrix.values.tolist()
x_labels = [f'Month {i}' for i in range(len(retention_matrix.columns))]
y_labels = retention_matrix.index.strftime('%Y-%m').tolist()

fig = go.Figure(data=go.Heatmap(
    z=z_data,
    x=x_labels,
    y=y_labels,
    colorscale='Viridis',
    colorbar=dict(title="Retention %")
))

fig.update_layout(title='Cohort Heatmap Diagnostic', height=600)

# Save with CDN to ensure it renders even if local scripts are missing
fig.write_html("test_cohort_heatmap.html", include_plotlyjs='cdn')
print("   ✅ Saved test_cohort_heatmap.html")

# TEST 2: Bar Chart
print("\n🧪 Generating test_retention_bars.html...")
avg_retention = retention_matrix.mean(axis=0)

fig2 = go.Figure()
fig2.add_trace(go.Bar(
    x=[f'Month {i}' for i in range(len(avg_retention))],
    y=avg_retention.values.tolist(),
    marker_color='teal'
))

fig2.update_layout(title='Retention Bar Chart Diagnostic', height=400)
fig2.write_html("test_retention_bars.html", include_plotlyjs='cdn')
print("   ✅ Saved test_retention_bars.html")

print("\n" + "="*80)
print("DONE. Please open the generated HTML files in your browser.")
print("="*80)