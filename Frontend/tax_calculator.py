import streamlit as st
import plotly.express as px

# Define tax slabs for Old and New Regimes (FY 2023-24)
def calculate_tax(individual_income, deductions, regime):
    taxable_income = individual_income - (50000 if regime == "old" else 0)  # Standard Deduction

    if regime == "new":
        # New Tax Regime Slabs (No Deductions Allowed)
        tax_slabs = [(0, 300000, 0), (300000, 600000, 5), (600000, 900000, 10), 
                     (900000, 1200000, 15), (1200000, 1500000, 20), (1500000, float("inf"), 30)]
    else:
        # Old Tax Regime Slabs (With Deductions)
        tax_slabs = [(0, 250000, 0), (250000, 500000, 5), (500000, 1000000, 20), 
                     (1000000, float("inf"), 30)]

        # Apply eligible deductions (80C, 80D, etc.)
        taxable_income -= deductions

    # Ensure taxable income is not negative
    taxable_income = max(0, taxable_income)

    # Compute tax based on slabs
    tax_payable = 0
    for lower, upper, rate in tax_slabs:
        if taxable_income > lower:
            tax_payable += (min(upper, taxable_income) - lower) * (rate / 100)
    
    # Apply rebate under Section 87A (New Regime up to ₹7,00,000)
    if taxable_income <= 700000 and regime == "new":
        tax_payable = 0

    return round(tax_payable, 2), taxable_income

def show_calculator():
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
            }
            .form-group {
                margin-bottom: 20px;
            }
        </style>
        <div class="container">
            <h1>💰 India Income Tax Calculator (FY 2023-24)</h1>
            <p style="color: gray;">Estimate your tax liability easily with our interactive tool!</p>
            <hr>
        </div>
    """, unsafe_allow_html=True)

    # Choose Tax Regime
    regime = st.radio("🔄 Select Tax Regime", ["old", "new"], index=1)

    with st.form("tax_calculation_form"):
        st.subheader("📋 Income Details")
        gross_salary = st.number_input("💼 Gross Salary (Annual)", min_value=0.0)
        rental_income = st.number_input("🏠 Rental Income", min_value=0.0)
        other_income = st.number_input("📜 Other Income", min_value=0.0)

        # Old Regime Deductions
        deductions = 0
        if regime == "old":
            st.subheader("📉 Deductions (Old Regime Only)")
            pf = st.number_input("💰 PF Contribution", min_value=0.0)
            life_insurance = st.number_input("🛡 Life Insurance Premium", min_value=0.0)
            elss = st.number_input("📈 ELSS Investment", min_value=0.0)
            medical_insurance = st.number_input("🏥 Medical Insurance (80D)", min_value=0.0)
            home_loan_interest = st.number_input("🏡 Home Loan Interest (24b)", min_value=0.0)
            deductions = pf + life_insurance + elss + medical_insurance + home_loan_interest

        calculate = st.form_submit_button("📊 Calculate Tax")

        if calculate:
            total_income = gross_salary + rental_income + other_income
            tax_payable, net_taxable_income = calculate_tax(total_income, deductions, regime)

            st.success(f"✅ Your tax liability under the {regime.capitalize()} Regime is: ₹{tax_payable:,.2f}")

            # Show detailed breakdown
            st.subheader("📌 Tax Breakdown")
            col1, col2 = st.columns(2)

            with col1:
                st.write("💵 Total Income:", f"₹{total_income:,.2f}")
                if regime == "old":
                    st.write("🔽 Total Deductions:", f"₹{deductions:,.2f}")
                st.write("📉 Net Taxable Income:", f"₹{net_taxable_income:,.2f}")

            with col2:
                st.write("💸 Tax Payable:", f"₹{tax_payable:,.2f}")

            # Prevent division by zero error
            if total_income > 0:
                st.progress(min(1, tax_payable / total_income))
            else:
                st.info("ℹ Enter income details to calculate tax.")

            # Tax Distribution Pie Chart
            if total_income > 0:
                labels = ["Tax Payable", "Remaining Income"]
                values = [tax_payable, max(0, total_income - tax_payable)]
                fig = px.pie(names=labels, values=values, title="💹 Tax Distribution", color_discrete_sequence=["red", "green"])
                st.plotly_chart(fig)
            else:
                st.info("ℹ No tax calculated yet. Enter valid income details.")
            
if __name__ == "__main__":
    show_calculator()