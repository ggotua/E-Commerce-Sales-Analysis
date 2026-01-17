"""
Cohort Analysis Diagnostic Script
Run this to identify why your cohort charts are empty
"""

import pandas as pd
import numpy as np
from datetime import datetime

print("="*80)
print("COHORT ANALYSIS DIAGNOSTIC")
print("="*80)

# ============================================================================
# STEP 1: Load and inspect data
# ============================================================================
print("\n📊 STEP 1: Loading data...")
try:
    data_cleaned = pd.read_csv('data_cleaned.csv', low_memory=False)
    print(f"   ✅ Data loaded: {len(data_cleaned):,} rows")
except FileNotFoundError:
    print("   ❌ ERROR: data_cleaned.csv not found in current directory")
    exit(1)
except Exception as e:
    print(f"   ❌ ERROR loading file: {e}")
    exit(1)

# ============================================================================
# STEP 2: Inspect columns
# ============================================================================
print("\n🔍 STEP 2: Inspecting columns...")
print(f"   Total columns: {len(data_cleaned.columns)}")
print(f"   Column names: {list(data_cleaned.columns)}")

# Check for required columns
required_cols = ['CustomerID', 'InvoiceDate', 'TotalPrice']
missing_cols = [col for col in required_cols if col not in data_cleaned.columns]

if missing_cols:
    print(f"\n   ❌ MISSING REQUIRED COLUMNS: {missing_cols}")
    print(f"   Available columns that might work:")
    for col in data_cleaned.columns:
        if 'customer' in col.lower() or 'invoice' in col.lower() or 'price' in col.lower() or 'total' in col.lower():
            print(f"      - {col}")
    exit(1)
else:
    print(f"   ✅ All required columns present: {required_cols}")

# ============================================================================
# STEP 3: Inspect data types and nulls
# ============================================================================
print("\n🔍 STEP 3: Data types and null counts...")
for col in required_cols:
    dtype = data_cleaned[col].dtype
    null_count = data_cleaned[col].isnull().sum()
    null_pct = (null_count / len(data_cleaned)) * 100
    print(f"   {col}:")
    print(f"      Type: {dtype}")
    print(f"      Nulls: {null_count:,} ({null_pct:.1f}%)")
    
    # Show sample values
    sample = data_cleaned[col].dropna().head(5).tolist()
    print(f"      Sample: {sample}")

# ============================================================================
# STEP 4: Check CustomerID validity
# ============================================================================
print("\n👥 STEP 4: Analyzing CustomerID...")
total_rows = len(data_cleaned)
null_customers = data_cleaned['CustomerID'].isnull().sum()
valid_customers = total_rows - null_customers
unique_customers = data_cleaned['CustomerID'].nunique()

print(f"   Total rows: {total_rows:,}")
print(f"   Rows with null CustomerID: {null_customers:,} ({null_customers/total_rows*100:.1f}%)")
print(f"   Rows with valid CustomerID: {valid_customers:,} ({valid_customers/total_rows*100:.1f}%)")
print(f"   Unique customers: {unique_customers:,}")

if unique_customers < 10:
    print(f"   ⚠️  WARNING: Very few unique customers ({unique_customers})")
    print(f"       Cohort analysis needs many customers over time")

# ============================================================================
# STEP 5: Check InvoiceDate validity
# ============================================================================
print("\n📅 STEP 5: Analyzing InvoiceDate...")
try:
    # Try to convert to datetime
    data_cleaned['InvoiceDate'] = pd.to_datetime(data_cleaned['InvoiceDate'], errors='coerce')
    
    null_dates = data_cleaned['InvoiceDate'].isnull().sum()
    valid_dates = total_rows - null_dates
    
    print(f"   Rows with null dates: {null_dates:,} ({null_dates/total_rows*100:.1f}%)")
    print(f"   Rows with valid dates: {valid_dates:,} ({valid_dates/total_rows*100:.1f}%)")
    
    if valid_dates > 0:
        min_date = data_cleaned['InvoiceDate'].min()
        max_date = data_cleaned['InvoiceDate'].max()
        date_range_months = ((max_date.year - min_date.year) * 12 + 
                            (max_date.month - min_date.month))
        
        print(f"   Date range: {min_date.date()} to {max_date.date()}")
        print(f"   Span: {date_range_months} months")
        
        if date_range_months < 2:
            print(f"   ⚠️  WARNING: Data spans less than 2 months!")
            print(f"       Cohort analysis needs multiple months of data")
    
except Exception as e:
    print(f"   ❌ ERROR parsing dates: {e}")

# ============================================================================
# STEP 6: Check combined validity
# ============================================================================
print("\n🔗 STEP 6: Checking combined data validity...")
df = data_cleaned[['CustomerID', 'InvoiceDate', 'TotalPrice']].copy()
initial_count = len(df)
print(f"   Initial rows: {initial_count:,}")

df = df.dropna(subset=['CustomerID', 'InvoiceDate'])
after_drop = len(df)
dropped = initial_count - after_drop
print(f"   After removing nulls: {after_drop:,}")
print(f"   Dropped: {dropped:,} ({dropped/initial_count*100:.1f}%)")

if after_drop == 0:
    print(f"\n   ❌ CRITICAL: NO VALID DATA AFTER REMOVING NULLS!")
    print(f"       This is why your cohort charts are empty.")
    print(f"\n   Possible solutions:")
    print(f"   1. Check if CustomerID/InvoiceDate columns are named differently")
    print(f"   2. Clean your data to remove nulls")
    print(f"   3. Use data_with_customers.csv if available")
    exit(1)

# ============================================================================
# STEP 7: Test cohort calculation
# ============================================================================
print("\n🔄 STEP 7: Testing cohort calculation...")
try:
    # Get first purchase date for each customer
    df['InvoiceMonth'] = df['InvoiceDate'].dt.to_period('M').dt.to_timestamp()
    df['CohortMonth'] = df.groupby('CustomerID')['InvoiceMonth'].transform('min')
    
    unique_cohorts = df['CohortMonth'].nunique()
    print(f"   Unique cohort months: {unique_cohorts}")
    
    if unique_cohorts < 2:
        print(f"   ⚠️  WARNING: Only {unique_cohorts} cohort month(s)")
        print(f"       Need multiple cohorts for meaningful analysis")
    
    # Calculate cohort index
    years_diff = df['InvoiceMonth'].dt.year - df['CohortMonth'].dt.year
    months_diff = df['InvoiceMonth'].dt.month - df['CohortMonth'].dt.month
    df['CohortIndex'] = years_diff * 12 + months_diff
    
    max_index = df['CohortIndex'].max()
    print(f"   Max cohort index: {max_index}")
    
    if max_index == 0:
        print(f"   ⚠️  WARNING: All customers only purchased in their first month")
        print(f"       No repeat purchases = no retention to track")
    
    # Create cohort table
    cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['CustomerID'].nunique().reset_index()
    cohort_data.rename(columns={'CustomerID': 'CustomerCount'}, inplace=True)
    
    print(f"   Cohort data points: {len(cohort_data)}")
    
    # Pivot
    cohort_pivot = cohort_data.pivot_table(
        index='CohortMonth',
        columns='CohortIndex',
        values='CustomerCount'
    )
    
    print(f"   Cohort matrix shape: {cohort_pivot.shape}")
    print(f"   Cohorts (rows): {cohort_pivot.shape[0]}")
    print(f"   Time periods (columns): {cohort_pivot.shape[1]}")
    
    if cohort_pivot.shape[0] == 0 or cohort_pivot.shape[1] == 0:
        print(f"\n   ❌ CRITICAL: Empty cohort matrix!")
        print(f"       This is why your charts are empty.")
    else:
        # Calculate retention
        cohort_size = cohort_pivot.iloc[:, 0]
        retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
        
        print(f"\n   ✅ SUCCESS! Cohort analysis working!")
        print(f"\n   Sample retention matrix (first 3 cohorts, first 5 months):")
        print(retention_matrix.iloc[:min(3, len(retention_matrix)), :min(5, len(retention_matrix.columns))])
        
        # Average retention
        if len(retention_matrix.columns) > 1:
            avg_retention = retention_matrix.mean(axis=0)
            print(f"\n   Average retention by month:")
            for i, val in enumerate(avg_retention[:min(6, len(avg_retention))]):
                print(f"      Month {i}: {val:.1f}%")

except Exception as e:
    print(f"\n   ❌ ERROR during cohort calculation: {e}")
    import traceback
    print(f"\n   Stack trace:")
    print(traceback.format_exc())

# ============================================================================
# STEP 8: Recommendations
# ============================================================================
print("\n" + "="*80)
print("📋 DIAGNOSTIC COMPLETE - SUMMARY")
print("="*80)

if after_drop > 0:
    print("\n✅ Data looks valid for cohort analysis")
    print("\nIf charts are still empty, check:")
    print("   1. Is plotly_dashboard.py in the same directory as data files?")
    print("   2. Did you run the FIXED version of the script?")
    print("   3. Check browser console for JavaScript errors")
    print("   4. Try opening docs/cohort_analysis.html directly in browser")
else:
    print("\n❌ Data has critical issues preventing cohort analysis")
    print("\nAction items:")
    print("   1. Fix null values in CustomerID and InvoiceDate")
    print("   2. Verify column names match exactly: CustomerID, InvoiceDate, TotalPrice")
    print("   3. Consider using data_with_customers.csv if it has fewer nulls")

print("\n" + "="*80)
print("💾 Save this output and share it for further debugging")
print("="*80)
