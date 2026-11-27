from pydantic import BaseModel
from typing import Optional


class LoanProfileCreate(BaseModel):

    # ==================================================
    # BASIC USER DETAILS
    # ==================================================

    name: str
    age: int


    # ==================================================
    # LOAN DETAILS
    # ==================================================

    loan_type_id: int
    loan_amount: float
    tenure: int
    loan_purpose: str


    # ==================================================
    # EMPLOYMENT DETAILS
    # ==================================================

    employment_type: str
    monthly_income: float
    employment_duration: int


    # ==================================================
    # EXISTING FINANCIAL DETAILS
    # ==================================================

    existing_emi: float
    monthly_expenses: float
    credit_score: int


    # ==================================================
    # GENERAL ASSET DETAILS
    # ==================================================

    asset_type: Optional[str] = None
    asset_value: Optional[float] = None


    # ==================================================
    # HOME LOAN
    # ==================================================

    property_type: Optional[str] = None
    property_location: Optional[str] = None


    # ==================================================
    # CAR / VEHICLE LOAN
    # ==================================================

    vehicle_type: Optional[str] = None
    vehicle_model: Optional[str] = None
    vehicle_price: Optional[float] = None


    # ==================================================
    # EDUCATION LOAN
    # ==================================================

    education_course: Optional[str] = None
    education_institution: Optional[str] = None
    education_cost: Optional[float] = None


    # ==================================================
    # BUSINESS LOAN
    # ==================================================

    business_type: Optional[str] = None
    business_name: Optional[str] = None
    business_annual_turnover: Optional[float] = None


    # ==================================================
    # GOLD LOAN
    # ==================================================

    gold_weight: Optional[float] = None
    gold_value: Optional[float] = None