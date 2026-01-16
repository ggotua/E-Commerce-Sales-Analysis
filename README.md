# E-Commerce Sales Analytics Dashboard

This project contains dashboards for analyzing e-commerce sales data. It includes a **Streamlit** app for local interactive analysis, and static dashboards generated with **Bokeh** and **Plotly**.

## Live Demo

[View Live Bokeh Dashboard](https://ggotua.github.io/E-Commerce-Sales-Analysis/)

## Data Source

The data used in this dashboard is from the UCI Machine Learning Repository: [Online Retail Data Set](https://archive.ics.uci.edu/ml/datasets/online+retail).

**Citation:** Daqing Chen, Sai Liang Sain, and Kun Guo, "Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining," Journal of Database Marketing & Customer Strategy Management, Vol. 19, No. 3, pp. 197-208, 2012 (Published online before print: 27 August 2012. doi: 10.1057/dbm.2012.17).

## Installation

1. Clone the repository: `git clone https://github.com/ggotua/E-Commerce-Sales-Analysis.git`
2. Navigate to the project directory: `cd E-Commerce-Sales-Analysis`
3. Install the required packages: `pip install -r requirements.txt`
4. Run the Streamlit app: `streamlit run streamlit_app.py`
5. Generate Bokeh dashboard: `python bokeh_dashboard.py`
6. Generate Plotly dashboard: `python plotly_dashboard.py`