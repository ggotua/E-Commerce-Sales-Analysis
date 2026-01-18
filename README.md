# E-Commerce Sales Analytics Dashboard

## 📊 Overview
This project provides analytics for e-commerce sales data using two interfaces:
1. **Streamlit App:** Interactive web application.
2. **Static Dashboard:** Pre-generated HTML reports with Plotly charts.

**Analysis Period:** Dec 2010 - Dec 2011

## 🚀 Features
- **Business Overview:** Key metrics including Total Revenue (£10.6M), Orders, and Average Order Value.
- **Sales Trends:** Analysis of monthly performance, day-of-week trends, and peak shopping hours.
- **Product Analysis:** Top performing products and Pareto (80/20) analysis.
- **Customer Insights:** RFM (Recency, Frequency, Monetary) segmentation and customer lifetime value.
- **Geographic Performance:** Market share and revenue breakdown across 38 countries.
- **Predictive Analytics:** Sales forecasting and cohort retention analysis.

## 🛠️ Installation

1. Ensure you have Python installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 📂 Data Requirements
The dashboard requires the following pre-processed CSV files to be present in the root directory:
- `data_cleaned.csv`: Cleaned transaction data.
- `data_with_customers.csv`: Data with customer details.
- `monthly_sales_summary.csv`: Aggregated monthly sales.
- `product_performance.csv`: Product-level metrics.
- `rfm_customer_segmentation.csv`: Customer segmentation data.
- `country_performance.csv`: Country-level performance metrics.

## 🏃‍♂️ Usage

### Option 1: Interactive Streamlit App
Run the interactive dashboard:
```bash
streamlit run streamlit_app.py
```

## ℹ️ Credits
- **Built with:** Streamlit, Plotly, Pandas
- **Data Source:** UCI Machine Learning Repository