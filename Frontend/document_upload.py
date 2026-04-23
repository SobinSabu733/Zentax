import streamlit as st
import requests

# Ensure session state has token
if 'token' not in st.session_state:
    st.session_state.token = None  # Set a default or handle login flow

def upload_document(file, document_type, assessment_year):
    if file is None or st.session_state.token is None:
        st.error("User not authenticated or no file selected.")
        return False
    
    headers = {'Authorization': f'Bearer {st.session_state.token}'}
    files = {'file': (file.name, file, file.type)}
    data = {'document_type': document_type, 'assessment_year': assessment_year}
    
    try:
        response = requests.post("http://localhost:8501/upload-document", headers=headers, files=files, data=data, timeout=5)
        response.raise_for_status()
        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        st.error(f"Upload failed: {e}")
        return False

def get_uploaded_documents():
    if st.session_state.token is None:
        return []
    
    headers = {'Authorization': f'Bearer {st.session_state.token}'}
    try:
        response = requests.get("http://localhost:8501/documents", headers=headers, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching documents: {e}")
        return []

def delete_document(document_id):
    if st.session_state.token is None:
        return False
    
    headers = {'Authorization': f'Bearer {st.session_state.token}'}
    try:
        response = requests.delete(f"http://localhost:8501/document/{document_id}", headers=headers, timeout=5)
        response.raise_for_status()
        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        st.error(f"Deletion failed: {e}")
        return False

def show_document_upload():
    # Custom CSS for the page
    st.markdown("""
        <style>
            body {
                background-color: #f4f6f9;
                font-family: 'Arial', sans-serif;
            }
            .header {
                text-align: center;
                color: #2d3e50;
                font-size: 32px;
                font-weight: bold;
                margin-top: 20px;
            }
            .subheader {
                color: #3c8d99;
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 20px;
            }
            .upload-container {
                background-color: #fff;
                padding: 25px;
                border-radius: 10px;
                box-shadow: 0px 4px 15px rgba(0, 0, 0, 0.1);
                margin-bottom: 20px;
            }
            .upload-btn {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            .upload-btn:hover {
                background-color: #45a049;
            }
            .document-list {
                margin-top: 20px;
                padding: 20px;
                background-color: #fff;
                border-radius: 10px;
                box-shadow: 0px 4px 15px rgba(0, 0, 0, 0.1);
            }
            .document-item {
                margin-bottom: 15px;
            }
            .guidelines, .checklist {
                background-color: #fff;
                padding: 15px;
                border-radius: 10px;
                box-shadow: 0px 4px 15px rgba(0, 0, 0, 0.1);
                margin-top: 20px;
            }
            .guidelines p, .checklist p {
                font-size: 14px;
                color: #333;
            }
            .privacy-note {
                font-size: 12px;
                color: #888;
                margin-top: 30px;
                text-align: center;
            }
            .checklist label {
                font-size: 14px;
                color: #333;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 class='header'>📂 Document Upload</h1>", unsafe_allow_html=True)
    
    # Document Upload Section
    st.markdown("<h2 class='subheader'>Upload New Document 📤</h2>", unsafe_allow_html=True)
    document_types = ["Form 16", "Form 26AS", "Bank Statement", "Investment Proof", "Rent Receipt", "Property Tax Receipt", "Other"]
    
    col1, col2 = st.columns(2)
    with col1:
        document_type = st.selectbox("Document Type 📄", document_types)
    with col2:
        assessment_year = st.selectbox("Assessment Year 🗓", [f"{year}-{year+1}" for year in range(2023, 2019, -1)])
    
    uploaded_file = st.file_uploader("Choose a file", type=['pdf', 'jpg', 'jpeg', 'png'])

    if uploaded_file and st.button("Upload Document 📤", key="upload_button", help="Click to upload your document"):
        if upload_document(uploaded_file, document_type, assessment_year):
            st.success("✅ Document uploaded successfully!")
        else:
            st.error("❌ Failed to upload document. Please try again.")

    # Document List Section
    st.markdown("<h2 class='subheader'>Uploaded Documents 🗃</h2>", unsafe_allow_html=True)
    documents = get_uploaded_documents()
    
    if documents:
        for doc in documents:
            with st.expander(f"{doc['document_type']} - {doc['uploaded_date']} 🗓"):
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.write(f"*Filename:* {doc['filename']}")
                    st.write(f"*Status:* {doc['status']}")
                with col2:
                    if st.button(f"View {doc['id']} 📖"):
                        st.write("View function to be implemented")  # Placeholder
                with col3:
                    if st.button(f"Delete {doc['id']} 🗑"):
                        if delete_document(doc['id']):
                            st.success("✅ Document deleted successfully!")
                            st.experimental_rerun()
                        else:
                            st.error("❌ Failed to delete document")
    else:
        st.info("📄 No documents uploaded yet.")
    
    # Document Guidelines
    st.markdown("<h2 class='subheader'>Document Guidelines 📋</h2>", unsafe_allow_html=True)
    guidelines = {
        "File Format": "PDF, JPG, JPEG, or PNG",
        "File Size": "Maximum 5 MB per file",
        "Image Quality": "Must be clearly legible",
        "Personal Information": "Should match your profile details"
    }
    with st.container():
        for key, value in guidelines.items():
            st.write(f"{key}:** {value}")
    
    # Document Checklist
    st.markdown("<h2 class='subheader'>Required Documents Checklist ✅</h2>", unsafe_allow_html=True)
    checklist = {
        "Form 16": "Annual salary statement from employer",
        "Form 26AS": "Annual tax credit statement",
        "Bank Statement": "For interest income and verification",
        "Investment Proofs": "For claiming deductions under 80C, 80D, etc.",
        "Rent Receipts": "If claiming HRA exemption",
        "Property Documents": "If claiming home loan benefits"
    }
    for doc_type, description in checklist.items():
        st.checkbox(f"{doc_type} - {description}", key=f"checklist_{doc_type}")

    # Privacy note at the bottom
    st.markdown("<p class='privacy-note'>🔒 Your documents are encrypted and securely stored.</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    show_document_upload()