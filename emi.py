def calculate_emi(loan_amount, annual_interest_rate, tenure_months):

    monthly_interest_rate = annual_interest_rate / (12 * 100)

    emi = (
        loan_amount
        * monthly_interest_rate
        * (1 + monthly_interest_rate) ** tenure_months
    ) / (
        (1 + monthly_interest_rate) ** tenure_months - 1
    )

    total_payment = emi * tenure_months

    total_interest = total_payment - loan_amount

    return {
        "monthly_emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2)
    }