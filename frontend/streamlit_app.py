import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000/api"

# Page config
st.set_page_config(
    page_title="Credit Card Statement Parser",

    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #000000;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        color: #000000;
    }
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.5rem;
        color: #721c24;
    }
    .info-card {
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 1rem;
        color: white;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown(
        '<h1 style="text-align:center; color:#000000;">Credit Card Statement Parser</h1>', 
        unsafe_allow_html=True
    )
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        # Card-style container
        st.markdown(
            """
            <div style="
                background-color:#f7f9fc;
                padding:20px;
                border-radius:12px;
                box-shadow: 2px 2px 12px rgba(0,0,0,0.05);
                text-align:center;
            ">
                <img src='https://img.icons8.com/fluency/96/000000/bank-card-back-side.png' width='80'/>
                <h3 style='color:#1f77b4; margin-top:10px;'>Navigation</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Navigation radio buttons
        page = st.radio(
            "",
            ["📤 Upload Statement", "📊 Dashboard", "📈 Analytics"],
            index=0
        )
        
        st.markdown("---")
        
        # Supported banks with emojis/icons
        with st.expander("🏦 Supported Banks", expanded=True):
            st.markdown("""
            <ul style="padding-left:10px; line-height:1.8; font-size:14px;">
                <li>🏦 <b>HDFC Bank</b></li>
                <li>🏦 <b>ICICI Bank</b></li>
                <li>🏦 <b>SBI Card</b></li>
                <li>🏦 <b>Axis Bank</b></li>
                <li>🏦 <b>American Express</b></li>
            </ul>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Footer
        st.markdown(
            "<p style='font-size:12px; color:gray; text-align:center;'>© 2025 Your Company</p>", 
            unsafe_allow_html=True
        )
    
    # Main content
    if page == "📤 Upload Statement":
        upload_page()
    elif page == "📊 Dashboard":
        dashboard_page()
    else:
        analytics_page()


def upload_page():
    st.header("Upload Credit Card Statement")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload credit card statement from HDFC, ICICI, SBI, Axis, or AMEX"
        )
        
        if uploaded_file is not None:
            if st.button("🔍 Parse Statement", type="primary"):
                with st.spinner("Processing PDF... This may take a few seconds"):
                    try:
                        # Send to API
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                        response = requests.post(f"{API_URL}/upload", files=files)
                        
                        if response.status_code == 200:
                            result = response.json()
                            data = result.get("data", {})
                            
                            st.markdown('<h4 style="text-align:center; color:green;">✅ Statement Parsed Successfully!</h4>', unsafe_allow_html=True)
                            
                            # Prepare table data
                            table_data = {
                                "Field": ["Bank", "Card Variant", "Last 4 Digits", "Due Date", "Total Due", "Billing Cycle"],
                                "Value": [
                                    data.get("bank_name", "N/A"),
                                    data.get("card_variant", "N/A"),
                                    data.get("last_4_digits", "N/A"),
                                    data.get("due_date", "N/A"),
                                    f"₹{data.get('total_amount_due', 0):,.2f}",
                                    data.get("billing_cycle", "N/A")
                                ]
                            }
                            
                            df = pd.DataFrame(table_data)
                            
                            # Display heading and table
                            st.markdown('<h3 style="text-align:left; color:#1f77b4;">📋 Extracted Information</h3>', unsafe_allow_html=True)
                            st.table(df)
                            
                            # Download button
                            if st.button("📥 Download as CSV"):
                                stmt_id = data.get("id")
                                if stmt_id:
                                    csv_response = requests.get(f"{API_URL}/export/{stmt_id}")
                                    st.download_button(
                                        label="💾 Save CSV File",
                                        data=csv_response.content,
                                        file_name=f"statement_{stmt_id}.csv",
                                        mime="text/csv"
                                    )
                        
                        else:
                            error_msg = response.json().get("detail", "Unknown error")
                            st.markdown(f'<div class="error-box">❌ Error: {error_msg}</div>', unsafe_allow_html=True)
                    
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to API server. Please ensure the backend is running on http://localhost:8000")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
    
    with col2:
        st.info("""
        **Supported Formats:**
        - PDF only
        - Text-based PDFs
        - Official bank statements
        
        **What we extract:**
        - Bank name
        - Card variant
        - Last 4 digits
        - Billing cycle
        - Payment due date
        - Total amount due
        """)

def dashboard_page():
    st.markdown('<h2 style="text-align:center; color:#000000;">📊 Statement Dashboard</h2>', unsafe_allow_html=True)
    st.markdown("---")

    try:
        response = requests.get(f"{API_URL}/history?limit=100")

        if response.status_code == 200:
            result = response.json()
            statements = result.get("data", [])

            if not statements:
                st.info("No statements uploaded yet. Go to the Upload page to get started!")
                return

            df = pd.DataFrame(statements)

            # === Summary Metrics as Beautiful Cards ===
            st.markdown("""
            <style>
                .metric-card {
                    background: linear-gradient(135deg, #6dd5ed, #2193b0);
                    color: white;
                    padding: 1.5rem;
                    border-radius: 1rem;
                    text-align: center;
                    font-weight: 600;
                    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                }
                .metric-value {
                    font-size: 2rem;
                    margin-top: 0.5rem;
                }
            </style>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns(4)
            total_due = df['total_amount_due'].sum()
            avg_due = df['total_amount_due'].mean()
            unique_banks = df['bank_name'].nunique()

            with col1:
                st.markdown(f"<div class='metric-card'>📄 Total Statements<div class='metric-value'>{len(df)}</div></div>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"<div class='metric-card'>💰 Total Due<div class='metric-value'>₹{total_due:,.2f}</div></div>", unsafe_allow_html=True)
            with col3:
                st.markdown(f"<div class='metric-card'>🏦 Banks<div class='metric-value'>{unique_banks}</div></div>", unsafe_allow_html=True)
            with col4:
                st.markdown(f"<div class='metric-card'>📊 Avg Due<div class='metric-value'>₹{avg_due:,.2f}</div></div>", unsafe_allow_html=True)

            st.markdown("---")


            # === Data Table ===
            st.subheader("📋 Recent Statements")
            display_df = df[[
                'bank_name', 'card_variant', 'last_4_digits',
                'due_date', 'total_amount_due', 'upload_timestamp'
            ]].copy()
            display_df.columns = ['Bank', 'Card Type', 'Last 4', 'Due Date', 'Amount Due (₹)', 'Uploaded']

            st.dataframe(display_df, use_container_width=True, hide_index=True)

            # === Download CSV ===
            st.markdown("---")
            if st.button("📥 Export All to CSV"):
                csv_response = requests.get(f"{API_URL}/export/all")
                st.download_button(
                    label="💾 Save All Statements CSV",
                    data=csv_response.content,
                    file_name="all_statements.csv",
                    mime="text/csv"
                )
        else:
            st.error("Failed to fetch data from API")
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API server.")
    except Exception as e:
        st.error(f"Error: {str(e)}")


def analytics_page():
    st.markdown('<h2 style="text-align:center; color:#000000;">📈 Analytics & Insights</h2>', unsafe_allow_html=True)
    st.markdown("---")

    try:
        response = requests.get(f"{API_URL}/stats")
        history_response = requests.get(f"{API_URL}/history?limit=100")

        if response.status_code == 200 and history_response.status_code == 200:
            stats = response.json().get("data", {})
            statements = history_response.json().get("data", [])

            if not statements:
                st.info("No data available for analytics yet.")
                return

            df = pd.DataFrame(statements)

            # --- 1. Bank-wise Analysis ---
            st.subheader("🏦 Bank-wise Distribution")

            col1, col2 = st.columns(2)

            with col1:
                bank_counts = df['bank_name'].value_counts()
                fig_pie = px.pie(
                    values=bank_counts.values,
                    names=bank_counts.index,
                    title="Distribution by Bank",
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_pie.update_traces(textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)

            with col2:
                bank_due = df.groupby('bank_name')['total_amount_due'].sum().sort_values(ascending=False)
                fig_bar = px.bar(
                    x=bank_due.index,
                    y=bank_due.values,
                    title="Total Amount Due by Bank",
                    labels={'x': 'Bank', 'y': 'Total Due (₹)'},
                    color=bank_due.values,
                    color_continuous_scale='Blues'
                )
                fig_bar.update_layout(template="plotly_white")
                st.plotly_chart(fig_bar, use_container_width=True)

            # --- 2. Upload Timeline ---
            st.subheader("📆 Upload Timeline")
            df['upload_date'] = pd.to_datetime(df['upload_timestamp']).dt.date
            timeline = df.groupby('upload_date').size().reset_index(name='count')

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=timeline['upload_date'],
                y=timeline['count'],
                mode='lines+markers',
                line=dict(color='#1f77b4', width=3),
                marker=dict(size=8),
                name="Uploads"
            ))
            fig_line.update_layout(
                title="Statements Uploaded Over Time",
                xaxis_title="Date",
                yaxis_title="Number of Uploads",
                template="plotly_white"
            )
            st.plotly_chart(fig_line, use_container_width=True)

            # --- 3. Top Cards ---
            st.subheader("💳 Top 5 Cards by Amount Due")
            top_cards = df.nlargest(5, 'total_amount_due')[[
                'bank_name', 'card_variant', 'last_4_digits', 'total_amount_due'
            ]]
            top_cards.columns = ['Bank', 'Card Type', 'Last 4 Digits', 'Total Amount Due (₹)']

            with st.expander("View Top Cards Table"):
                st.table(top_cards.style.format({'Total Amount Due (₹)': '₹{:,.2f}'.format}))

        else:
            st.error("Failed to fetch analytics data")
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API server.")
    except Exception as e:
        st.error(f"Error: {str(e)}")



if __name__ == "__main__":
    main()