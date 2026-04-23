import streamlit as st
import requests
import re
import time

if 'page' not in st.session_state:
    st.session_state.page = 'login'
# Initialize step in session state if not already present
if 'step' not in st.session_state:
    st.session_state.step = 1

# Apply global styling for the entire auth module
def apply_global_styling():
    st.markdown("""
        <style>
            /* Global Styles */
            .main {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            /* Card Styles */
            .auth-card {
                background: white;
                padding: 30px;
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                margin-bottom: 20px;
                border-top: 5px solid #3b82f6;
            }
            
            /* Header Styles */
            .auth-header {
                text-align: center;
                margin-bottom: 25px;
            }
            
            .auth-title {
                font-size: 32px;
                font-weight: 600;
                color: #1e3a8a;
                margin-bottom: 5px;
            }
            
            .auth-subtitle {
                font-size: 16px;
                color: #6b7280;
                margin-bottom: 20px;
            }
            
            /* Form Field Styles */
            .form-label {
                font-weight: 500;
                color: #4b5563;
                margin-bottom: 5px;
            }
            
            /* Button Styles */
            .primary-button {
                background-color: #3b82f6;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 6px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.2s ease;
                width: 100%;
                margin-top: 15px;
                text-align: center;
            }
            
            .primary-button:hover {
                background-color: #2563eb;
                box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
            }
            
            .secondary-button {
                background-color: #9ca3af;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 6px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.2s ease;
                width: 100%;
                margin-top: 15px;
                text-align: center;
            }
            
            .secondary-button:hover {
                background-color: #6b7280;
                box-shadow: 0 4px 12px rgba(107, 114, 128, 0.3);
            }
            
            /* Step Progress */
            .step-progress {
                display: flex;
                justify-content: space-between;
                margin-bottom: 30px;
                position: relative;
            }

            .step-progress:before {
                content: '';
                position: absolute;
                top: 15px;
                left: 0;
                right: 0;
                height: 2px;
                background: #e5e7eb;
                z-index: 0;
            }

            .step-container {
                display: flex;
                flex-direction: column;
                align-items: center;
                width: 33.33%;
            }

            .step { 
                width: 30px;
                height: 30px;
                border-radius: 50%;
                background: white;
                border: 2px solid #e5e7eb;
                color: #9ca3af;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 600;
                position: relative;
                z-index: 1;
                margin-bottom: 5px;
            }

            .step.active {
                background: #3b82f6;
                border-color: #3b82f6;
                color: white;
            }

            .step.completed {
                background: #10b981;
                border-color: #10b981;
                color: white;
            }

            .step-label {
                font-size: 12px;
                color: #6b7280;
                text-align: center;
                white-space: nowrap;
            }
            
            /* Loader */
            .loader {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #3b82f6;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 20px auto;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            /* Error and Success Messages */
            .error-msg {
                color: #dc2626;
                background-color: #fee2e2;
                padding: 10px;
                border-radius: 6px;
                margin: 10px 0;
                font-weight: 500;
                display: flex;
                align-items: center;
            }
            
            .error-msg:before {
                content: '⚠';
                margin-right: 8px;
            }
            
            .success-msg {
                color: #059669;
                background-color: #d1fae5;
                padding: 10px;
                border-radius: 6px;
                margin: 10px 0;
                font-weight: 500;
                display: flex;
                align-items: center;
            }
            
            .success-msg:before {
                content: '✅';
                margin-right: 8px;
            }
            
            /* Links */
            .auth-links {
                text-align: center;
                margin-top: 20px;
                padding-top: 15px;
                border-top: 1px solid #e5e7eb;
            }
            
            .auth-link {
                color: #3b82f6;
                text-decoration: none;
                font-weight: 500;
                transition: color 0.2s ease;
            }
            
            .auth-link:hover {
                color: #1e40af;
                text-decoration: underline;
            }
            
            /* Password strength bar */
            .password-strength-container {
                margin-top: 5px;
                margin-bottom: 15px;
            }
            
            .password-strength-bar {
                height: 5px;
                border-radius: 3px;
                background: #e5e7eb;
                margin-top: 5px;
                overflow: hidden;
            }
            
            .password-strength-fill {
                height: 100%;
                border-radius: 3px;
                transition: width 0.3s ease, background-color 0.3s ease;
            }
            
            .password-strength-text {
                font-size: 12px;
                margin-top: 3px;
            }
            
            /* Responsive design */
            @media (max-width: 768px) {
                .auth-card {
                    padding: 20px;
                }
                
                .auth-title {
                    font-size: 28px;
                }
            }
        </style>
    """, unsafe_allow_html=True)

# Login functionality with enhanced UI
def show_login():
    apply_global_styling()
    
    st.markdown("<div class='auth-header'>", unsafe_allow_html=True)
    st.markdown("<h1 class='auth-title'>Welcome to ZenTax</h1>", unsafe_allow_html=True)
    st.markdown("<p class='auth-subtitle'>Login to manage your tax filings with ease</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
    
    with st.form("login_form", clear_on_submit=False):
        st.markdown("<div class='form-label'>PAN Number</div>", unsafe_allow_html=True)
        pan = st.text_input("Input field", placeholder="Enter your PAN number", key="login_pan").upper()
        
        st.markdown("<div class='form-label'>Password</div>", unsafe_allow_html=True)
        password = st.text_input("Input field", placeholder="Enter your password", type="password", key="login_password")
        
        remember_me = st.checkbox("Remember me for 30 days")
        
        submitted = st.form_submit_button("Login", use_container_width=True)
        
        if submitted:
            if not pan or not password:
                st.markdown("<div class='error-msg'>Please fill all the fields</div>", unsafe_allow_html=True)
            else:
                # Validate PAN format
                is_valid, error_msg = validate_pan(pan)
                if not is_valid:
                    st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                else:
                    # Show loading state
                    st.markdown("<div class='loader'></div>", unsafe_allow_html=True)
                    
                    try:
                        with st.spinner("Verifying your credentials..."):
                            # Simulate network delay for better UX
                            time.sleep(1)
                            
                            response = requests.post(
                                "http://localhost:5000/auth/login",
                                json={
                                    "pan_number": pan,
                                    "password": password,
                                    "remember_me": remember_me
                                }
                            )
                            
                            if response.status_code == 200:
                                data = response.json()
                                st.session_state['token'] = data['access_token']
                                st.session_state['user'] = data['user']
                                st.markdown("<div class='success-msg'>Login successful! Redirecting to dashboard...</div>", unsafe_allow_html=True)
                                time.sleep(1)  # Give user time to see success message
                                st.rerun()
                            else:
                                error_message = response.json().get('error', 'Login failed. Please check your credentials.')
                                st.markdown(f"<div class='error-msg'>{error_message}</div>", unsafe_allow_html=True)
                    except requests.exceptions.RequestException as e:
                        st.markdown(f"<div class='error-msg'>Connection error: {str(e)}</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Use buttons with session state for navigation instead of URL links
    st.markdown("<div class='auth-links'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Sign Up", key="signup_btn"):
            st.session_state.page = 'signup'
            st.rerun()
    with col2:
        if st.button("Reset Password", key="reset_btn"):
            st.session_state.page = 'reset_password'
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# Validators with improved error messages
def validate_pan(pan):
    if not pan:
        return False, "PAN number cannot be empty"
    if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]$', pan):
        return False, "Invalid PAN format. Should be 5 letters + 4 digits + 1 letter"
    return True, ""

def validate_aadhaar(aadhaar):
    if not aadhaar:
        return False, "Aadhaar number cannot be empty"
    if not aadhaar.isdigit():
        return False, "Aadhaar should contain only digits"
    if len(aadhaar) != 12:
        return False, "Aadhaar should be exactly 12 digits"
    return True, ""

def validate_mobile(mobile):
    if not mobile:
        return False, "Mobile number cannot be empty"
    if not mobile.isdigit():
        return False, "Mobile should contain only digits"
    if len(mobile) != 10:
        return False, "Mobile should be exactly 10 digits"
    return True, ""

def validate_email(email):
    if not email:
        return False, "Email cannot be empty"
    if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
        return False, "Invalid email format"
    return True, ""

def validate_password(password):
    if not password:
        return False, "Password cannot be empty", 0
    
    strength = 0
    feedback = ""
    
    # Calculate password strength score (0-100)
    if len(password) >= 8:
        strength += 25
    if re.search(r'[A-Z]', password):
        strength += 25
    if re.search(r'[0-9]', password):
        strength += 25
    if re.search(r'[^A-Za-z0-9]', password):
        strength += 25
    
    # Generate feedback based on strength
    if strength < 25:
        feedback = "Very weak"
        color = "#ef4444"  # red
    elif strength < 50:
        feedback = "Weak"
        color = "#f97316"  # orange
    elif strength < 75:
        feedback = "Moderate"
        color = "#eab308"  # yellow
    else:
        feedback = "Strong"
        color = "#10b981"  # green
    
    return (strength >= 50), feedback, strength, color



# Signup functionality with enhanced UI
def show_signup_page():
    apply_global_styling()
    st.markdown("<h1>Sign Up</h1>", unsafe_allow_html=True)
    
    # Initialize session state
    if "step" not in st.session_state:
        st.session_state.step = 1

    if "signup_data" not in st.session_state:
        st.session_state.signup_data = {"address": {}}

    st.markdown("<div class='auth-header'>", unsafe_allow_html=True)
    st.markdown("<h1 class='auth-title'>Create Your ZenTax Account</h1>", unsafe_allow_html=True)
    st.markdown("<p class='auth-subtitle'>Simplify your tax filing journey</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Progress bar for steps
    st.markdown("<div class='step-progress'>", unsafe_allow_html=True)
    
    # Loop through the steps
    for i in range(1, 4):
        step_class = "step"
        if i < st.session_state.step:
            step_class += " completed"
        elif i == st.session_state.step:
            step_class += " active"
    
        step_label = ""
        if i == 1:
            step_label = "Personal Details"
        elif i == 2:
            step_label = "Address"
        else:
            step_label = "Account Setup"
    
        # Create a container div for each step and its label
        st.markdown(f"<div class='step-container'><div class='{step_class}'>{i}</div><div class='step-label'>{step_label}</div></div>", unsafe_allow_html=True)

    # Close the step-progress div after the loop
    st.markdown("</div>", unsafe_allow_html=True)

    # Start the auth card after the progress bar
    st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
    
    # Step 1: Personal Information
    if st.session_state.step == 1:
        st.subheader("Personal Details")
        st.markdown("<p>Please provide your personal identification details</p>", unsafe_allow_html=True)

        full_name = st.text_input("Full Name*", placeholder="Enter your full name", value=st.session_state.signup_data.get("full_name", ""))
        pan = st.text_input("PAN Number*", placeholder="Enter your PAN number", value=st.session_state.signup_data.get("pan_number", "")).upper()
        aadhaar = st.text_input("Aadhaar Number*", placeholder="Enter your 12-digit Aadhaar number", value=st.session_state.signup_data.get("aadhaar_number", ""))
        mobile = st.text_input("Mobile Number*", placeholder="Enter your 10-digit mobile number", value=st.session_state.signup_data.get("mobile", ""))

        if st.button("Continue to Address Details", use_container_width=True):
            error_found = False
            
            if not full_name:
                st.markdown("<div class='error-msg'>Full name is required</div>", unsafe_allow_html=True)
                error_found = True
                
            is_valid, error_msg = validate_pan(pan)
            if not is_valid:
                st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                error_found = True
            
            is_valid, error_msg = validate_aadhaar(aadhaar)
            if not is_valid:
                st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                error_found = True
                
            is_valid, error_msg = validate_mobile(mobile)
            if not is_valid:
                st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                error_found = True
            
            if not error_found:
                # Store Step 1 data
                st.session_state.signup_data.update({
                    "full_name": full_name,
                    "pan_number": pan,
                    "aadhaar_number": aadhaar,
                    "mobile": mobile,
                })
                st.session_state.step = 2  # Move to Step 2
                st.rerun()

    # Step 2: Address
    elif st.session_state.step == 2:
        st.subheader("Address Details")
        st.markdown("<p>Where should we send your tax-related communications?</p>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            address_line1 = st.text_input("Address Line 1*", placeholder="Building No., Street", value=st.session_state.signup_data["address"].get("line1", ""))
        with col2:
            address_line2 = st.text_input("Address Line 2", placeholder="Locality, Landmark (Optional)", value=st.session_state.signup_data["address"].get("line2", ""))
            
        col1, col2 = st.columns(2)
        with col1:
            city = st.text_input("City*", placeholder="City", value=st.session_state.signup_data["address"].get("city", ""))
        with col2:
            pincode = st.text_input("Pincode*", placeholder="6-digit pincode", value=st.session_state.signup_data["address"].get("pincode", ""))
            
        state = st.selectbox("State*", ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
                                      "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
                                      "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
                                      "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim",
                                      "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
                                      "West Bengal"], index=0)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Back to Personal Details", use_container_width=True):
                st.session_state.step = 1
                st.rerun()
        with col2:
            if st.button("Continue to Account Setup", use_container_width=True):
                error_found = False
                
                if not address_line1:
                    st.markdown("<div class='error-msg'>Address Line 1 is required</div>", unsafe_allow_html=True)
                    error_found = True
                    
                if not city:
                    st.markdown("<div class='error-msg'>City is required</div>", unsafe_allow_html=True)
                    error_found = True
                    
                if not pincode:
                    st.markdown("<div class='error-msg'>Pincode is required</div>", unsafe_allow_html=True)
                    error_found = True
                elif not pincode.isdigit() or len(pincode) != 6:
                    st.markdown("<div class='error-msg'>Pincode should be a 6-digit number</div>", unsafe_allow_html=True)
                    error_found = True
                
                if not error_found:
                    # Store Step 2 data
                    st.session_state.signup_data["address"] = {
                        "line1": address_line1,
                        "line2": address_line2 or "",
                        "city": city,
                        "state": state,
                        "pincode": pincode
                    }
                    st.session_state.step = 3  # Move to Step 3 (Password)
                    st.rerun()

    # Step 3: Account Setup
    elif st.session_state.step == 3:
        st.subheader("Account Setup")
        st.markdown("<p>Create your login credentials</p>", unsafe_allow_html=True)

        email = st.text_input("Email Address*", placeholder="Enter your email address", value=st.session_state.signup_data.get("email", ""))
        
        # Interactive password field with strength meter
        password = st.text_input("Create Password*", type="password", placeholder="Minimum 8 characters")
        if password:
            is_valid, feedback, strength, color = validate_password(password)
            st.markdown(f"""
                <div class='password-strength-container'>
                    <div class='password-strength-bar'>
                        <div class='password-strength-fill' style='width: {strength}%; background-color: {color};'></div>
                    </div>
                    <div class='password-strength-text' style='color: {color};'>{feedback} password</div>
                </div>
            """, unsafe_allow_html=True)
            
            if not is_valid:
                st.markdown("""
                    <div style='font-size: 12px; color: #6b7280; margin-bottom: 10px;'>
                        Password should:
                        <ul style='margin-top: 5px; padding-left: 20px;'>
                            <li>Be at least 8 characters long</li>
                            <li>Include at least one uppercase letter</li>
                            <li>Include at least one number</li>
                            <li>Include at least one special character</li>
                        </ul>
                    </div>
                """, unsafe_allow_html=True)
        
        confirm_password = st.text_input("Confirm Password*", type="password", placeholder="Re-enter your password")
        if password and confirm_password and password != confirm_password:
            st.markdown("<div class='error-msg'>Passwords do not match</div>", unsafe_allow_html=True)
            
        with st.expander("Terms and Conditions"):
            st.markdown("""
                ### ZenTax Terms of Service
                
                By creating an account, you agree to our Terms of Service which includes:
                
                1. Privacy Policy: We collect and process your personal information in accordance with our Privacy Policy.
                2. Account Security: You are responsible for maintaining the security of your account credentials.
                3. Data Usage: The information you provide will be used to process your tax filings and provide related services.
                4. Communications: We may send you important notifications regarding your tax filings and account.
                
                For complete terms, please visit our website.
            """)
            
        agree = st.checkbox("I agree to the Terms and Conditions")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Back to Address Details", use_container_width=True):
                st.session_state.step = 2
                st.rerun()
        with col2:
            if st.button("Complete Registration", use_container_width=True):
                error_found = False
                
                is_valid, error_msg = validate_email(email)
                if not is_valid:
                    st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                    error_found = True
                
                if not password:
                    st.markdown("<div class='error-msg'>Password is required</div>", unsafe_allow_html=True)
                    error_found = True
                else:
                    is_valid, feedback, strength, _ = validate_password(password)
                    if not is_valid:
                        st.markdown("<div class='error-msg'>Password is not strong enough</div>", unsafe_allow_html=True)
                        error_found = True
                        
                if password != confirm_password:
                    st.markdown("<div class='error-msg'>Passwords do not match</div>", unsafe_allow_html=True)
                    error_found = True
                    
                if not agree:
                    st.markdown("<div class='error-msg'>You must agree to the Terms and Conditions</div>", unsafe_allow_html=True)
                    error_found = True
                
                if not error_found:
                    st.session_state.signup_data.update({
                        "email": email,
                        "password": password
                    })

                    # Show loading state
                    st.markdown("<div class='loader'></div>", unsafe_allow_html=True)
                    
                    try:
                        with st.spinner("Creating your account..."):
                            # Simulate network delay for better UX
                            time.sleep(1.5)
                            
                            response = requests.post("http://localhost:5000/auth/signup", json=st.session_state.signup_data)

                            if response.status_code == 201:
                                st.markdown("<div class='success-msg'>Registration successful! You can now login to your account.</div>", unsafe_allow_html=True)
                                time.sleep(1)  # Give user time to see success message
                                st.session_state.step = 1  # Reset form
                                st.session_state.signup_data = {"address": {}}  # Clear data
                                # Redirect to login page
                                st.query_params["page"] = "login"
                                st.rerun()
                            else:
                                error_message = response.json().get('error', 'Registration failed. Please try again.')
                                st.markdown(f"<div class='error-msg'>{error_message}</div>", unsafe_allow_html=True)
                    except requests.exceptions.RequestException as e:
                        st.markdown(f"<div class='error-msg'>Connection error: {str(e)}</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)  # Close auth-card container
    
    # Show login link at the bottom
    st.markdown("<div class='auth-links'>", unsafe_allow_html=True)
    if st.button("Back to Login"):
        st.session_state.page = 'login'
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# Password reset functionality with enhanced UI
def show_reset_password():
    apply_global_styling()
    st.markdown("<h1>Reset Password</h1>", unsafe_allow_html=True)
    
    st.markdown("<div class='auth-header'>", unsafe_allow_html=True)
    st.markdown("<h1 class='auth-title'>Reset Your Password</h1>", unsafe_allow_html=True)
    st.markdown("<p class='auth-subtitle'>We'll send you a link to reset your password</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
    
    with st.form("reset_password_form", clear_on_submit=False):
        st.markdown("<div class='form-label'>Email Address</div>", unsafe_allow_html=True)
        email = st.text_input("", placeholder="Enter your registered email address")
        
        st.markdown("<div class='form-label'>PAN Number</div>", unsafe_allow_html=True)
        pan = st.text_input("", placeholder="Enter your PAN number").upper()
        
        submitted = st.form_submit_button("Send Reset Link", use_container_width=True)
        
        if submitted:
            error_found = False
            
            is_valid, error_msg = validate_email(email)
            if not is_valid:
                st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                error_found = True
                
            is_valid, error_msg = validate_pan(pan)
            if not is_valid:
                st.markdown(f"<div class='error-msg'>{error_msg}</div>", unsafe_allow_html=True)
                error_found = True
            
            if not error_found:
                # Show loading state
                st.markdown("<div class='loader'></div>", unsafe_allow_html=True)
                
                try:
                    with st.spinner("Processing your request..."):
                        # Simulate network delay for better UX
                        time.sleep(1.5)
                        
                        response = requests.post(
                            "http://localhost:5000/auth/reset-password-request",
                            json={
                                "email": email,
                                "pan_number": pan
                            }
                        )
                        
                        if response.status_code == 200:
                            st.markdown("""
                                <div class='success-msg'>
                                    If your account exists, a password reset link has been sent to your email.
                                    Please check your inbox (and spam folder).
                                </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown("<div class='error-msg'>An error occurred. Please try again later.</div>", unsafe_allow_html=True)
                except requests.exceptions.RequestException:
                    st.markdown("<div class='error-msg'>Connection error. Please check your internet connection and try again.</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='auth-links'>", unsafe_allow_html=True)
    if st.button("Back to Login"):
        st.session_state.page = 'login'
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# User logout confirmation
def show_logout_modal():
    st.markdown("""
        <style>
            .logout-modal {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0, 0, 0, 0.5);
                display: flex;
                align-items:center;
                justify-content: center;
                z-index: 1000;
            }
            
            .logout-modal-content {
                background-color: white;
                padding: 30px;
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
                max-width: 400px;
                width: 90%;
            }
            
            .logout-modal-title {
                font-size: 20px;
                font-weight: 600;
                margin-bottom: 15px;
                color: #1e3a8a;
            }
            
            .logout-modal-buttons {
                display: flex;
                justify-content: space-between;
                margin-top: 20px;
            }
            
            .logout-modal-button {
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 500;
                cursor: pointer;
                width: 48%;
                text-align: center;
            }
            
            .logout-cancel {
                background-color: #e5e7eb;
                color: #4b5563;
            }
            
            .logout-confirm {
                background-color: #ef4444;
                color: white;
            }
        </style>
        
        <div class="logout-modal">
            <div class="logout-modal-content">
                <div class="logout-modal-title">Logout Confirmation</div>
                <p>Are you sure you want to logout from your account?</p>
                <div class="logout-modal-buttons">
                    <div class="logout-modal-button logout-cancel" onclick="history.back()">Cancel</div>
                    <div class="logout-modal-button logout-confirm" onclick="window.location.href='/?page=login&logout=true'">Logout</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# Main function to route to the appropriate auth page
def auth_router():
    # Get query parameters properly
    query_params = st.query_params  # This ensures query_params is correctly assigned

    page = query_params.get("page", ["login"])[0]  # Extract the page parameter with a default fallback

    # Handle logout functionality
    if "logout" in query_params and query_params.get("logout")[0] == "true":
        if "token" in st.session_state:
            # Perform logout API call
            try:
                requests.post(
                    "http://localhost:5000/auth/logout",
                    headers={"Authorization": f"Bearer {st.session_state.token}"}
                )
            except Exception as e:
                print(f"Logout API call failed: {e}")  # Log the error, but continue logout

            # Clear session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]

            st.markdown("<div class='success-msg'>You have been successfully logged out.</div>", unsafe_allow_html=True)
            time.sleep(1)
            st.query_params["page"] = "login"
            st.rerun()

    # Route to the appropriate page
    if page == "signup":
        show_signup_page()
    elif page == "reset_password":
        show_reset_password()
    elif page == "logout_confirm":
        show_logout_modal()
    else:  # Default to login
        show_login()
        
# Main entry point for the auth module
def main():
    apply_global_styling()
    auth_router()

if __name__ == "__main__":
    main()