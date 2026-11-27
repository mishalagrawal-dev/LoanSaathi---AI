def calculate_eligible_loan(
    monthly_income,
    existing_emi,
    monthly_expenses,
    credit_score,
    employment_duration,
    requested_amount,
    tenure_months,
    interest_rate,
    bank_max_loan
):
    """
    LoanSaathi AI - Loan Eligibility Estimator

    This is a demo estimation model.
    It does NOT represent actual bank approval.

    Calculation flow:

    Income
        ↓
    Existing EMI + Expenses
        ↓
    Available Income
        ↓
    Affordable EMI
        ↓
    Loan Amount Supported by EMI
        ↓
    Credit Score Adjustment
        ↓
    Employment Duration Adjustment
        ↓
    Bank Maximum Loan Limit
        ↓
    Estimated Eligible Amount
    """

    # --------------------------------------------------
    # STEP 1: Calculate available monthly income
    # --------------------------------------------------

    available_income = (
        monthly_income
        - existing_emi
        - monthly_expenses
    )

    # If there is no money left after existing
    # commitments and expenses, the profile is
    # not suitable for an additional loan.
    if available_income <= 0:

        return {
            "requested_amount": round(float(requested_amount), 2),
            "estimated_eligible_amount": 0,
            "maximum_loan_bank_provides": float(bank_max_loan),
            "available_income": round(available_income, 2),
            "maximum_affordable_emi": 0,
            "status": "NOT_ELIGIBLE",
            "message": (
                "Current income may not support "
                "an additional loan payment."
            )
        }

    # --------------------------------------------------
    # STEP 2: Decide affordable EMI
    # --------------------------------------------------
    #
    # For this demo we use 40% of available income
    # as the maximum affordable additional EMI.
    #
    # This is only a demo estimation rule.
    # It is NOT a real bank underwriting policy.
    # --------------------------------------------------

    maximum_affordable_emi = available_income * 0.40

    # --------------------------------------------------
    # STEP 3: Calculate loan amount supported by EMI
    # --------------------------------------------------

    monthly_rate = interest_rate / (12 * 100)

    number_of_months = tenure_months

    if number_of_months <= 0:

        return {
            "requested_amount": round(float(requested_amount), 2),
            "estimated_eligible_amount": 0,
            "maximum_loan_bank_provides": float(bank_max_loan),
            "available_income": round(available_income, 2),
            "maximum_affordable_emi": round(
                maximum_affordable_emi,
                2
            ),
            "status": "NOT_ELIGIBLE",
            "message": "Invalid loan tenure."
        }

    # --------------------------------------------------
    # EMI-to-loan reverse calculation
    # --------------------------------------------------

    if monthly_rate > 0:

        eligible_amount = (
            maximum_affordable_emi
            * (
                (1 + monthly_rate) ** number_of_months
                - 1
            )
        ) / (
            monthly_rate
            * (1 + monthly_rate) ** number_of_months
        )

    else:

        eligible_amount = (
            maximum_affordable_emi
            * number_of_months
        )

    # --------------------------------------------------
    # STEP 4: Credit score adjustment
    # --------------------------------------------------

    profile_factor = 1.0

    if credit_score >= 750:

        profile_factor += 0.10

    elif credit_score >= 700:

        profile_factor += 0.05

    elif credit_score < 650:

        profile_factor -= 0.15

    # --------------------------------------------------
    # STEP 5: Employment duration adjustment
    # --------------------------------------------------

    if employment_duration >= 36:

        profile_factor += 0.05

    elif employment_duration < 12:

        profile_factor -= 0.05

    # --------------------------------------------------
    # Keep adjustment within reasonable demo limits
    # --------------------------------------------------

    profile_factor = max(
        0.75,
        min(profile_factor, 1.15)
    )

    eligible_amount = (
        eligible_amount * profile_factor
    )

    # --------------------------------------------------
    # STEP 6: Respect bank maximum loan limit
    # --------------------------------------------------

    eligible_amount = min(
        eligible_amount,
        float(bank_max_loan)
    )

    # --------------------------------------------------
    # STEP 7: Round down to nearest ₹1,000
    # --------------------------------------------------

    eligible_amount = (
        int(eligible_amount // 1000)
        * 1000
    )

    # --------------------------------------------------
    # STEP 8: Determine eligibility status
    # --------------------------------------------------

    if eligible_amount <= 0:

        status = "NOT_ELIGIBLE"

        message = (
            "The current profile does not show "
            "sufficient repayment capacity."
        )

    elif requested_amount <= eligible_amount:

        status = "WITHIN_ELIGIBILITY"

        message = (
            "Your requested amount is within "
            "the estimated eligibility."
        )

    else:

        status = "HIGHER_THAN_ELIGIBLE"

        message = (
            "Your requested amount is higher "
            "than the estimated eligibility."
        )

    # --------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------

    return {

        "requested_amount": round(
            float(requested_amount),
            2
        ),

        "estimated_eligible_amount": eligible_amount,

        "maximum_loan_bank_provides": float(
            bank_max_loan
        ),

        "available_income": round(
            available_income,
            2
        ),

        "maximum_affordable_emi": round(
            maximum_affordable_emi,
            2
        ),

        "status": status,

        "message": message
    }