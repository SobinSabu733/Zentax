import streamlit as st
import plotly.express as px
from auth import show_login, show_signup_page
import tax_calculator
import dashboard
import refund_tracker
import tax_updates
import chatbot_ui
import document_upload  
from streamlit_option_menu import option_menu

def main():
    st.set_page_config(page_title="ZenTax", layout="wide")
    
    with st.spinner("Loading ZenTax..."):
        st.toast("Welcome to ZenTax!", icon="🎉")
    
    dark_mode = st.sidebar.toggle("Dark Mode", value=False)
    theme_color = "#222" if dark_mode else "#4CAF50"
    background_color = "#333" if dark_mode else "#f8f9fa"
    text_color = "white" if dark_mode else "black"
    
    with st.sidebar:
        st.image("zentax_logo.png", width=180)
        st.markdown(f"""
            <h1 style='text-align: center; color: {theme_color};'>ZenTax</h1>
            <p style='text-align: center; font-size: 14px; color: gray;'>Your trusted tax companion</p>
            <hr>
        """, unsafe_allow_html=True)
        
    if 'token' not in st.session_state:
        with st.sidebar:
            page = option_menu(
                "Welcome to ZenTax", 
                ["Login", "Sign Up"],
                icons=["box-arrow-in-right", "person-plus"],
                menu_icon="house", 
                default_index=0
            )
        if page == "Login":
            show_login()
        else:
            show_signup_page()
    else:
        with st.sidebar:
            st.markdown(f"<h2 style='color: {theme_color};'>ZenTax Portal</h2>", unsafe_allow_html=True)
            page = option_menu(
                "Navigate to",
                ["Dashboard", "Tax Calculator", "Refund Tracker", "Tax Updates", "Document Upload", "Chatbot"],
                icons=["speedometer", "calculator", "cash", "newspaper", "cloud-upload", "chat-dots"],
                menu_icon="list", 
                default_index=0
            )
            st.image("user_profile.png", width=100)
            st.progress(0.5)
            st.markdown("Daily Tax Tip: Keep track of deductible expenses! 📊")
            st.markdown("<hr>", unsafe_allow_html=True)
            if st.button("Logout", key="logout_btn"):
                st.session_state.clear()
                st.rerun()

        if page == "Dashboard":
            dashboard.show_dashboard()
            fig = px.pie(values=[30, 40, 30], names=["Income Tax", "Deductions", "Refunds"], title="Tax Overview")
            st.plotly_chart(fig)
        elif page == "Tax Calculator":
            tax_calculator.show_calculator()
        elif page == "Refund Tracker":
            refund_tracker.show_tracker()
        elif page == "Tax Updates":
            tax_updates.show_updates()
        elif page == "Document Upload":
            document_upload.show_document_upload()
            uploaded_file = st.file_uploader("Upload your tax document", type=["jpg", "png", "pdf"])
            if uploaded_file is not None:
                st.success("File uploaded successfully!")
        elif page == "Chatbot":
            chatbot_ui.show_chatbot()
        else:
            st.error("Page not found!")

if __name__ == "__main__":
    main()