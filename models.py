from sqlalchemy import Column, Integer, String, Numeric, Text, ForeignKey
from database import Base


# ==========================================
# LOAN TYPE MODEL
# ==========================================

class LoanType(Base):
    __tablename__ = "loan_types"

    id = Column(Integer, primary_key=True)

    name = Column(
        String(100),
        unique=True
    )

    collateral_status = Column(
        String(30)
    )

    asset_type = Column(
        String(100)
    )

    employment_types = Column(
        String(255)
    )

    description = Column(
        String(255)
    )


# ==========================================
# BANK MODEL
# ==========================================

class Bank(Base):
    __tablename__ = "banks"

    id = Column(Integer, primary_key=True)

    name = Column(String(100))

    min_income = Column(Numeric)

    min_credit_score = Column(Integer)

    max_loan_amount = Column(Numeric)

    min_tenure = Column(Integer)

    max_tenure = Column(Integer)

    interest_rate = Column(Numeric)

    processing_fee = Column(Numeric)

    employment_types = Column(String(255))


# ==========================================
# LOAN PROFILE MODEL
# ==========================================

class LoanProfile(Base):
    __tablename__ = "loan_profiles"

    id = Column(Integer, primary_key=True)

    name = Column(String(100))

    age = Column(Integer)

    loan_type_id = Column(
        Integer,
        ForeignKey("loan_types.id")
    )

    employment_type = Column(String(50))

    monthly_income = Column(Numeric)

    employment_duration = Column(Integer)

    existing_emi = Column(Numeric)

    monthly_expenses = Column(Numeric)

    credit_score = Column(Integer)

    loan_amount = Column(Numeric)

    tenure = Column(Integer)

    loan_purpose = Column(String(100))


# ==========================================
# LOAN ASSET / LOAN-SPECIFIC DETAILS MODEL
# ==========================================

class LoanAsset(Base):
    __tablename__ = "loan_assets"

    id = Column(
        Integer,
        primary_key=True
    )

    profile_id = Column(
        Integer,
        ForeignKey("loan_profiles.id"),
        nullable=False
    )

    # General asset information
    asset_type = Column(
        String(100)
    )

    asset_value = Column(
        Numeric
    )

    # --------------------------------------
    # HOME LOAN
    # --------------------------------------

    property_type = Column(
        String(100)
    )

    property_location = Column(
        String(255)
    )

    # --------------------------------------
    # VEHICLE LOAN
    # --------------------------------------

    vehicle_type = Column(
        String(100)
    )

    vehicle_model = Column(
        String(150)
    )

    vehicle_price = Column(
        Numeric
    )

    # --------------------------------------
    # EDUCATION LOAN
    # --------------------------------------

    education_course = Column(
        String(150)
    )

    education_institution = Column(
        String(200)
    )

    education_cost = Column(
        Numeric
    )

    # --------------------------------------
    # BUSINESS LOAN
    # --------------------------------------

    business_type = Column(
        String(150)
    )

    business_name = Column(
        String(200)
    )

    business_annual_turnover = Column(
        Numeric
    )

    # --------------------------------------
    # GOLD LOAN
    # --------------------------------------

    gold_weight = Column(
        Numeric
    )

    gold_value = Column(
        Numeric
    )


# ==========================================
# APPLICATION MODEL
# ==========================================

class Application(Base):
    __tablename__ = "applications"

    id = Column(
        Integer,
        primary_key=True
    )

    profile_id = Column(
        Integer,
        ForeignKey("loan_profiles.id")
    )

    bank_id = Column(
        Integer,
        ForeignKey("banks.id")
    )

    status = Column(
        String(50)
    )

    fit_score = Column(
        Integer
    )

    reason = Column(
        Text
    )


# ==========================================
# SIMULATION MODEL
# ==========================================

class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(
        Integer,
        primary_key=True
    )

    profile_id = Column(
        Integer
    )

    loan_amount = Column(
        Numeric
    )

    tenure = Column(
        Integer
    )

    interest_rate = Column(
        Numeric
    )

    emi = Column(
        Numeric
    )

    readiness_score = Column(
        Integer
    )


# ==========================================
# BANK DOCUMENT MODEL
# ==========================================

class BankDocument(Base):
    __tablename__ = "bank_documents"

    id = Column(
        Integer,
        primary_key=True
    )

    bank_id = Column(
        Integer,
        ForeignKey("banks.id")
    )

    document_name = Column(
        String(150)
    )

    description = Column(
        String(255)
    )


# ==========================================
# DOCUMENT SUBMISSION MODEL
# ==========================================

class DocumentSubmission(Base):
    __tablename__ = "document_submissions"

    id = Column(
        Integer,
        primary_key=True
    )

    profile_id = Column(
        Integer,
        ForeignKey("loan_profiles.id")
    )

    bank_id = Column(
        Integer,
        ForeignKey("banks.id")
    )

    document_name = Column(
        String(150)
    )

    file_name = Column(
        String(255)
    )

    status = Column(
        String(50),
        default="SUBMITTED"
    )

    submitted_at = Column(
        __import__("sqlalchemy").TIMESTAMP
    )

    verified_at = Column(
        __import__("sqlalchemy").TIMESTAMP,
        nullable=True
    )