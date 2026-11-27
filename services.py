def calculate_bank_match(profile, bank):
    score = 0
    reasons = []

    # -------------------------
    # 1. INCOME SCORE - 25
    # -------------------------

    income_ratio = float(profile.monthly_income) / float(bank.min_income)

    if income_ratio >= 1.5:
        score += 25
        reasons.append("Income is significantly above bank minimum")
    elif income_ratio >= 1.2:
        score += 22
        reasons.append("Income is comfortably above bank minimum")
    elif income_ratio >= 1.0:
        score += 18
        reasons.append("Income requirement is satisfied")
    else:
        score += 0
        reasons.append("Income is below bank minimum")

    # -------------------------
    # 2. CREDIT SCORE - 25
    # -------------------------

    credit_difference = (
        profile.credit_score - bank.min_credit_score
    )

    if credit_difference >= 100:
        score += 25
        reasons.append("Credit score is excellent for this bank")
    elif credit_difference >= 50:
        score += 22
        reasons.append("Credit score is well above bank minimum")
    elif credit_difference >= 0:
        score += 18
        reasons.append("Credit score requirement is satisfied")
    else:
        score += 0
        reasons.append("Credit score is below bank minimum")

    # -------------------------
    # 3. LOAN AMOUNT SCORE - 20
    # -------------------------

    loan_ratio = (
        float(profile.loan_amount) /
        float(bank.max_loan_amount)
    )

    if loan_ratio <= 0.40:
        score += 20
        reasons.append("Requested amount is comfortably within bank limit")
    elif loan_ratio <= 0.70:
        score += 17
        reasons.append("Requested amount is well within bank limit")
    elif loan_ratio <= 1.0:
        score += 14
        reasons.append("Requested amount is within bank limit")
    else:
        score += 0
        reasons.append("Requested amount exceeds bank limit")

    # -------------------------
    # 4. TENURE SCORE - 15
    # -------------------------

    if bank.min_tenure <= profile.tenure <= bank.max_tenure:

        tenure_range = bank.max_tenure - bank.min_tenure

        if tenure_range > 0:
            position = (
                profile.tenure - bank.min_tenure
            ) / tenure_range
        else:
            position = 0

        if position <= 0.50:
            score += 15
            reasons.append("Requested tenure is well supported")
        else:
            score += 13
            reasons.append("Requested tenure is supported")

    else:
        score += 0
        reasons.append("Requested tenure is outside bank range")

    # -------------------------
    # 5. EMPLOYMENT SCORE - 15
    # -------------------------

    employment_types = bank.employment_types.lower()
    user_employment = profile.employment_type.lower()

    if user_employment in employment_types:
        score += 15
        reasons.append("Employment type is supported")
    else:
        score += 0
        reasons.append("Employment type may not be supported")

    return score, reasons