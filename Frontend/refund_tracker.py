import streamlit as st
import requests
import pandas as pd
from datetime import datetime

def get_refund_status(acknowledgment_number):
    if 'token' not in st.session_state:
        st.error("🚨 User not authenticated. Please log in.")
        return None
    
    headers = {'Authorization': f'Bearer {st.session_state.token}'}
    try:
        response = requests.get(f"http://localhost:5000/refund-status/{acknowledgment_number}", headers=headers)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            st.warning("⚠ Invalid acknowledgment number. Please verify and try again.")
        else:
            st.error(f"❌ Error fetching refund status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"🔴 Connection error: {e}")
    return None

def show_tracker():
    st.markdown("""
        <h1 style='text-align: center; color: #4CAF50; font-family: Arial, sans-serif;'>💰 Tax Refund Tracker 💰</h1>
        <p style='text-align: center; font-size: 16px; color: gray;'>Track your refund status with ease!</p>
        <hr>
    """, unsafe_allow_html=True)
    
    acknowledgment_number = st.text_input("🔎 Enter Acknowledgment Number", help="This is the number you received after filing your tax return")
    
    status_icons = {
        'Processing': "🟡", 
        'Verified': "🔵", 
        'Approved': "🟢", 
        'Disbursed': "✅", 
        'Unknown': "❓"
    }
    
    if acknowledgment_number:
        status = get_refund_status(acknowledgment_number)
        
        if status:
            st.subheader("📊 Refund Status")
            
            status_map = {'Processing': 1, 'Verified': 2, 'Approved': 3, 'Disbursed': 4}
            current_status = status.get('status', 'Unknown')
            progress = status_map.get(current_status, 0) / 4
            
            st.progress(progress)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("💵 Refund Amount", f"₹{status.get('refund_amount', 0):,.2f}")
                st.write(f"📝 Status: {status_icons.get(current_status, '❓')} <b>{current_status}</b>", unsafe_allow_html=True)
            
            with col2:
                st.write(f"📅 Last Updated: {status.get('last_updated', 'N/A')}")
                st.write(f"📆 Expected Credit Date: {status.get('expected_date', 'TBD')}")
            
            if 'history' in status:
                st.subheader("📜 Status History")
                df = pd.DataFrame(status['history'])
                
                if not df.empty:
                    df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
                    st.table(df)
                else:
                    st.info("ℹ No history available.")
            
            st.subheader("📢 Additional Information")
            st.info("📞 If your refund is delayed beyond the expected date, contact the Income Tax Department at 1800-XXX-XXXX")
            
            if st.button("📄 Download Refund Statement"):
                statement = f"""
                Tax Refund Statement
                -------------------
                Acknowledgment Number: {acknowledgment_number}
                Status: {current_status}
                Amount: ₹{status.get('refund_amount', 0):,.2f}
                Last Updated: {status.get('last_updated', 'N/A')}
                """
                st.download_button(label="💾 Save Statement", data=statement, file_name=f"refund_statement_{acknowledgment_number}.txt", mime="text/plain")
        else:
            st.error("❌ Unable to fetch refund status. Please verify your acknowledgment number and try again later.")
    
    st.subheader("🧮 Refund Calculator")
    st.write("💡 Estimate your potential refund based on your tax payments")
    
    with st.form("refund_calculator"):
        tax_paid = st.number_input("💰 Total Tax Paid", min_value=0.0)
        tax_liability = st.number_input("📊 Actual Tax Liability", min_value=0.0)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            calculate_btn = st.form_submit_button("🔍 Calculate Potential Refund")
        with col2:
            reset_btn = st.form_submit_button("🔄 Reset", help="Clear all inputs")
        
        if calculate_btn:
            refund_amount = max(0, tax_paid - tax_liability)
            st.success(f"🎉 Estimated Refund Amount: ₹{refund_amount:,.2f}")
            
            if refund_amount > 0:
                st.info("ℹ Note: This is just an estimate. Actual refund amount may vary based on assessment by the Income Tax Department.")
        
        if reset_btn:
            st.rerun()