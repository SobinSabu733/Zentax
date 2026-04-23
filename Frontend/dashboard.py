import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Ensure session state has token and user details
if 'token' not in st.session_state:
    st.session_state.token = None  # Handle authentication properly
if 'user' not in st.session_state:
    st.session_state.user = {'full_name': 'Guest', 'pan_number': 'N/A', 'email': 'N/A'}
if 'page' not in st.session_state:
    st.session_state.page = 'Dashboard'  # Default page

def get_tax_history():
    """Fetch tax history from the API if authenticated."""
    if st.session_state.token is None:
        return []
    
    headers = {'Authorization': f'Bearer {st.session_state.token}'}
    try:
        response = requests.get("http://localhost:5000/tax-history", headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching tax history: {e}")
        return []

def show_dashboard():
    """Display the tax dashboard."""
    st.markdown("""
        <style>
            .container {
                background-color: #f4f6f9;
                border-radius: 10px;
                padding: 20px;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
                margin-bottom: 20px;
            }
            h1 {
                font-family: 'Arial', sans-serif;
                color: #4CAF50;
                font-size: 36px;
                text-align: center;
            }
            h2, h3 {
                font-family: 'Arial', sans-serif;
                color: #333;
            }
            .metric {
                background-color: #e0f7fa;
                padding: 10px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            .button-container {
                display: flex;
                justify-content: space-around;
                padding: 10px;
            }
            .button {
                padding: 12px 25px;
                font-size: 18px;
                border-radius: 30px;
                cursor: pointer;
                background-color: #4CAF50;
                color: white;
                border: none;
            }
            .button:hover {
                background-color: #45a049;
            }
        </style>
    """, unsafe_allow_html=True)

    # Dashboard Title
    st.markdown("<h1>📊 Tax Dashboard</h1>", unsafe_allow_html=True)
    
    # User Profile Summary
    st.subheader("👤 Profile Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"Welcome, {st.session_state.user.get('full_name', 'Guest')}! 😊")
        st.write(f"📅 PAN: {st.session_state.user.get('pan_number', 'N/A')}")
        st.write(f"📧 Email: {st.session_state.user.get('email', 'N/A')}")
    
    with col2:
        st.markdown('<div class="metric">Current Assessment Year: 2023-24</div>', unsafe_allow_html=True)
    
    # Tax Filing History
    tax_history = get_tax_history()
    if tax_history:
        st.subheader("📜 Tax Filing History")
        df = pd.DataFrame(tax_history)
        
        if not df.empty:
            # Tax Liability Trend Bar Chart
            fig = px.bar(df, x='assessment_year', y='tax_payable', title='📉 Tax Liability Trend')
            st.plotly_chart(fig)
            
            # Income Breakdown Pie Chart
            latest_return = df.iloc[-1]
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Gross Salary', 'Rental Income', 'Other Income'],
                values=[latest_return.get('gross_salary', 0),
                        latest_return.get('rental_income', 0),
                        latest_return.get('other_income', 0)],
                hole=0.4
            )])
            fig_pie.update_layout(title='💰 Income Breakdown')
            st.plotly_chart(fig_pie)
    else:
        st.info("No tax history available. 📚")

    # Important Dates and Deadlines
    st.subheader("🗓 Important Dates")
    today = datetime.now()
    
    deadlines = [
        {'description': 'Due date for filing ITR', 'date': '31 Jul 2025',
         'days_left': (datetime(2025, 7, 31) - today).days},
        {'description': 'Due date for tax audit cases', 'date': '31 Oct 2025',
         'days_left': (datetime(2025, 10, 31) - today).days}
    ]
    
    for deadline in deadlines:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"{deadline['description']}")
        with col2:
            st.write(f"📅 {deadline['date']}")
        with col3:
            st.write(f"⏳ {deadline['days_left']} days left" if deadline['days_left'] > 0 else "❌ Expired")
    
    # Quick Actions
    st.subheader("⚡ Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💼 Calculate Tax"):
            st.session_state['page'] = 'Tax Calculator'
            st.rerun()  # Reload the page to show the new page

    with col2:
        if st.button("💸 Track Refund"):
            st.session_state['page'] = 'Refund Tracker'
            st.rerun()  # Reload the page to show the new page

    with col3:
        if st.button("📤 Upload Documents"):
            st.session_state['page'] = 'Document Upload'
            st.rerun()  # Reload the page to show the new page

# Run the dashboard if this file is executed directly
if __name__ == "__main__":
    show_dashboard()