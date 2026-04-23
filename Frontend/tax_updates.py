import streamlit as st
from datetime import datetime

def get_tax_updates():
    # Mock data for tax updates
    mock_data = {
        "latest": [
            {
                "title": "New Tax Filing Deadline 🗓",
                "description": "The tax filing deadline has been extended to 31st August 2025.",
                "date": "2025-03-31",
                "link": "https://www.incometaxindia.gov.in/"
            },
            {
                "title": "TDS/TCS Rate Change 💸",
                "description": "The TDS rate on dividends has been updated to 10%.",
                "date": "2025-03-25",
                "link": "http://cleartax.in/s/tds-rate-chart" 
            }
        ]
    }
    
    # Return the mock data
    return mock_data

def show_updates():
    st.markdown("""
        <style>
            .container {
                padding: 20px;
                background-color: #f4f6f9;
                border-radius: 15px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            h1 {
                color: #4CAF50;
                font-family: 'Arial', sans-serif;
                text-align: center;
                font-size: 2em;
            }
            h2 {
                font-family: 'Arial', sans-serif;
                color: #00796b;
            }
            p {
                color: #616161;
                font-size: 16px;
            }
            .expander {
                background-color: #e0f7fa;
                border-radius: 10px;
                padding: 15px;
            }
            .expander h3 {
                color: #00796b;
                font-size: 1.1em;
            }
            .resources, .faq {
                margin-top: 20px;
                background-color: #ffffff;
                padding: 10px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            .resources a, .faq a {
                color: #00796b;
                text-decoration: none;
            }
            .resources a:hover, .faq a:hover {
                text-decoration: underline;
            }
            .subscribe-form {
                background-color: #ffffff;
                padding: 15px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
        </style>
    """, unsafe_allow_html=True)

    st.title("📢 Tax Updates & News")

    # Latest Updates Section
    st.subheader("📰 Latest Updates")
    updates = get_tax_updates()
    if updates and 'latest' in updates:
        for update in updates['latest']:
            with st.expander(update.get('title', 'Untitled Update')):
                st.write(update.get('description', 'No description available.'))
                st.caption(f"Published on: {update.get('date', 'Unknown')}")
                if update.get('link'):
                    st.markdown(f"[🔗 Read more]({update['link']})", unsafe_allow_html=True)  # Clickable link
    else:
        st.info("No recent updates available.")

    # Due Dates Calendar
    st.subheader("⏰ Important Due Dates")
    current_month = datetime.now().strftime("%B %Y")
    st.write(f"Due dates for {current_month}")
    
    due_dates = [
        { 'date': '7th of every month', 'description': 'TDS/TCS deposit due date' },
        { 'date': '15th of every month', 'description': 'Form 16B issuance due date' },
        { 'date': '31st July 2024', 'description': 'ITR filing due date for AY 2024-25' }
    ]
    
    for due_date in due_dates:
        col1, col2 = st.columns([1, 3])
        col1.write(f"📅 {due_date['date']}")
        col2.write(f"📋 {due_date['description']}")
    
    # Tax Resources
    st.subheader("📚 Tax Resources")
    resources = [
        { 
            'title': 'Income Tax Act, 1961 📖', 
            'description': 'Complete text with amendments',
            'link': 'https://www.incometaxindia.gov.in/pages/acts/income-tax-act.aspx'
        },
        { 
            'title': 'Tax Forms & Utilities 📝', 
            'description': 'Download official tax forms',
            'link': 'https://www.incometax.gov.in/iec/foportal/downloads'
        },
        { 
            'title': 'Tax Calculator 💡', 
            'description': 'Calculate tax for AY 2024-25',
            'link': 'https://www.incometaxindia.gov.in/pages/tools/tax-calculator.aspx'
        }
    ]
    
    col1, col2 = st.columns(2)
    for i, resource in enumerate(resources):
        with (col1 if i % 2 == 0 else col2):
            st.markdown(f"{resource['title']}")  # Display title in bold
            st.write(resource['description'])  # Display description
            st.markdown(f"[🔗 Access {resource['title']}]({resource['link']})", unsafe_allow_html=True)  # Clickable link
    
    # FAQ Section
    st.subheader("❓ Frequently Asked Questions")
    faqs = [
        { 'question': 'When is the ITR filing due?', 'answer': '31st July 2024' },
        { 'question': 'What are the tax slabs?', 'answer': '[Check latest tax slabs](https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-1?utm_source=)' },
        { 'question': 'How can I claim a tax refund?', 'answer': '[Learn about tax refunds](https://eportal.incometax.gov.in/iec/foservices/#/know-refund-status/user-information)' }
    ]
    
    for faq in faqs:
        with st.expander(faq['question']):
            st.markdown(faq['answer'])
    
    # Subscription for Updates
    st.subheader("✉ Stay Updated with Tax News")
    with st.form("update_subscription"):
        email = st.text_input("📧 Enter your Email Address")
        preferences = st.multiselect(
            "🔍 Select preferences", ["Tax News", "Due Dates", "Policy Changes", "Tax Saving Tips"]
        )
        if st.form_submit_button("Subscribe"):
            if email and preferences:
                st.success("🎉 Successfully subscribed to tax updates!")
            else:
                st.error("⚠ Please fill in all fields.")

if __name__ == "__main__":
    show_updates()