from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from database import get_db

from models import (
    LoanType,
    LoanProfile,
    LoanAsset,
    Bank,
    Application,
    Simulation,
    BankDocument,
    DocumentSubmission
)

from schemas import LoanProfileCreate
from services import calculate_bank_match
from emi import calculate_emi
from eligibility import calculate_eligible_loan

from pydantic import BaseModel
from datetime import datetime


# ==================================================
# APPLICATION
# ==================================================

app = FastAPI(
    title="LoanSaathi AI",
    description="Smart Loan Assistance Backend",
    version="1.0"
)


# ==================================================
# CORS
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# BASIC ROUTES
# ==================================================

@app.get("/")
def home():

    return {
        "message": "LoanSaathi AI Backend is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==================================================
# CREATE LOAN PROFILE
# ==================================================

@app.post("/loan-profile")
def create_loan_profile(
    profile_data: LoanProfileCreate,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------
    # CHECK SELECTED LOAN TYPE
    # --------------------------------------------------

    loan_type = db.query(LoanType).filter(
        LoanType.id == profile_data.loan_type_id
    ).first()

    if not loan_type:

        raise HTTPException(
            status_code=400,
            detail="Invalid loan type selected"
        )


    # --------------------------------------------------
    # BASIC EMPLOYMENT TYPE VALIDATION
    # --------------------------------------------------

    allowed_employment_types = [
        item.strip().lower()
        for item in loan_type.employment_types.split(",")
    ]

    user_employment_type = (
        profile_data.employment_type
        .strip()
        .lower()
    )

    employment_supported = (
        user_employment_type
        in allowed_employment_types
    )


    if not employment_supported:

        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    "The selected employment type "
                    "does not match the selected loan type."
                ),
                "loan_type": loan_type.name,
                "allowed_employment_types": (
                    loan_type.employment_types
                )
            }
        )


    # --------------------------------------------------
    # CREATE PROFILE
    # --------------------------------------------------

    profile = LoanProfile(

        name=profile_data.name,

        age=profile_data.age,

        loan_type_id=profile_data.loan_type_id,

        employment_type=profile_data.employment_type,

        monthly_income=profile_data.monthly_income,

        employment_duration=profile_data.employment_duration,

        existing_emi=profile_data.existing_emi,

        monthly_expenses=profile_data.monthly_expenses,

        credit_score=profile_data.credit_score,

        loan_amount=profile_data.loan_amount,

        tenure=profile_data.tenure,

        loan_purpose=profile_data.loan_purpose
    )


    db.add(profile)

    db.commit()

    db.refresh(profile)


    # ==================================================
    # SAVE LOAN-SPECIFIC DETAILS
    # ==================================================

    loan_asset = None


    # --------------------------------------------------
    # HOME LOAN
    # --------------------------------------------------

    if loan_type.name == "Home Loan":

        loan_asset = LoanAsset(

            profile_id=profile.id,

            asset_type=profile_data.asset_type,

            asset_value=profile_data.asset_value,

            property_type=profile_data.property_type,

            property_location=profile_data.property_location
        )


    # --------------------------------------------------
    # CAR / VEHICLE LOAN
    # --------------------------------------------------

    elif loan_type.name == "Car/Vehicle Loan":

        loan_asset = LoanAsset(

            profile_id=profile.id,

            asset_type=profile_data.asset_type,

            asset_value=profile_data.vehicle_price,

            vehicle_type=profile_data.vehicle_type,

            vehicle_model=profile_data.vehicle_model,

            vehicle_price=profile_data.vehicle_price
        )


    # --------------------------------------------------
    # EDUCATION LOAN
    # --------------------------------------------------

    elif loan_type.name == "Education Loan":

        loan_asset = LoanAsset(

            profile_id=profile.id,

            asset_type=profile_data.asset_type,

            asset_value=profile_data.education_cost,

            education_course=profile_data.education_course,

            education_institution=(
                profile_data.education_institution
            ),

            education_cost=profile_data.education_cost
        )


    # --------------------------------------------------
    # BUSINESS LOAN
    # --------------------------------------------------

    elif loan_type.name == "Business Loan":

        loan_asset = LoanAsset(

            profile_id=profile.id,

            asset_type=profile_data.asset_type,

            asset_value=profile_data.asset_value,

            business_type=profile_data.business_type,

            business_name=profile_data.business_name,

            business_annual_turnover=(
                profile_data.business_annual_turnover
            )
        )


    # --------------------------------------------------
    # GOLD LOAN
    # --------------------------------------------------

    elif loan_type.name == "Gold Loan":

        loan_asset = LoanAsset(

            profile_id=profile.id,

            asset_type=profile_data.asset_type,

            asset_value=profile_data.gold_value,

            gold_weight=profile_data.gold_weight,

            gold_value=profile_data.gold_value
        )


    # --------------------------------------------------
    # PERSONAL LOAN
    # --------------------------------------------------

    elif loan_type.name == "Personal Loan":

        # No loan asset record is required.

        loan_asset = None


    # --------------------------------------------------
    # SAVE LOAN-SPECIFIC RECORD
    # --------------------------------------------------

    if loan_asset is not None:

        db.add(loan_asset)

        db.commit()

        db.refresh(loan_asset)


    # ==================================================
    # RESPONSE
    # ==================================================

    return {

        "message":
            "Loan profile created successfully",

        "profile_id":
            profile.id,

        "loan_type": {

            "id":
                loan_type.id,

            "name":
                loan_type.name,

            "collateral_status":
                loan_type.collateral_status,

            "asset_type":
                loan_type.asset_type,

            "employment_types":
                loan_type.employment_types,

            "description":
                loan_type.description
        },

        "asset_details_saved":
            loan_asset is not None
    }


# ==================================================
# GET LOAN TYPES
# ==================================================

@app.get("/loan-types")
def get_loan_types(
    db: Session = Depends(get_db)
):

    loan_types = db.query(LoanType).order_by(
        LoanType.id
    ).all()

    return {

        "loan_types": [

            {

                "id":
                    loan_type.id,

                "name":
                    loan_type.name,

                "collateral_status":
                    loan_type.collateral_status,

                "asset_type":
                    loan_type.asset_type,

                "employment_types":
                    loan_type.employment_types,

                "description":
                    loan_type.description
            }

            for loan_type in loan_types
        ]
    }


# ==================================================
# FIND BANK MATCHES + ELIGIBILITY + EMI
# ==================================================

@app.get("/bank-matches/{profile_id}")
def get_bank_matches(
    profile_id: int,
    db: Session = Depends(get_db)
):

    profile = db.query(LoanProfile).filter(
        LoanProfile.id == profile_id
    ).first()

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Loan profile not found"
        )


    # --------------------------------------------------
    # GET SELECTED LOAN TYPE
    # --------------------------------------------------

    loan_type = db.query(LoanType).filter(
        LoanType.id == profile.loan_type_id
    ).first()

    if not loan_type:

        raise HTTPException(
            status_code=400,
            detail="Loan type associated with profile not found"
        )


    # --------------------------------------------------
    # GET BANKS
    # --------------------------------------------------

    banks = db.query(Bank).all()

    results = []


    for bank in banks:

        # --------------------------------------------------
        # BANK MATCH SCORE
        # --------------------------------------------------

        score, reasons = calculate_bank_match(
            profile,
            bank
        )


        # --------------------------------------------------
        # LOAN ELIGIBILITY ESTIMATION
        # --------------------------------------------------

        eligibility = calculate_eligible_loan(

            monthly_income=float(
                profile.monthly_income
            ),

            existing_emi=float(
                profile.existing_emi
            ),

            monthly_expenses=float(
                profile.monthly_expenses
            ),

            credit_score=profile.credit_score,

            employment_duration=(
                profile.employment_duration
            ),

            requested_amount=float(
                profile.loan_amount
            ),

            tenure_months=profile.tenure,

            interest_rate=float(
                bank.interest_rate
            ),

            bank_max_loan=float(
                bank.max_loan_amount
            )
        )


        # --------------------------------------------------
        # EMI CALCULATION
        # --------------------------------------------------

        emi_result = calculate_emi(

            float(profile.loan_amount),

            float(bank.interest_rate),

            profile.tenure
        )


        # --------------------------------------------------
        # PROCESSING FEE
        # --------------------------------------------------

        processing_fee_amount = (

            float(profile.loan_amount)

            * float(bank.processing_fee)

            / 100
        )


        # --------------------------------------------------
        # SAVE APPLICATION MATCH
        # --------------------------------------------------

        application = Application(

            profile_id=profile.id,

            bank_id=bank.id,

            status="MATCHED",

            fit_score=score,

            reason="; ".join(reasons)
        )

        db.add(application)


        # --------------------------------------------------
        # BANK RESULT
        # --------------------------------------------------

        results.append({

            "bank_id":
                bank.id,

            "bank_name":
                bank.name,

            "loan_type_id":
                loan_type.id,

            "loan_type":
                loan_type.name,

            "match_score":
                score,

            "reasons":
                reasons,

            "requested_amount":
                float(profile.loan_amount),

            "requested_tenure":
                profile.tenure,

            "interest_rate":
                float(bank.interest_rate),

            "processing_fee":
                float(bank.processing_fee),

            "processing_fee_amount":
                round(
                    processing_fee_amount,
                    2
                ),

            "max_loan_amount":
                float(bank.max_loan_amount),

            "min_tenure":
                bank.min_tenure,

            "max_tenure":
                bank.max_tenure,

            "employment_types":
                bank.employment_types,

            "estimated_eligible_amount":
                eligibility[
                    "estimated_eligible_amount"
                ],

            "eligibility_status":
                eligibility[
                    "status"
                ],

            "eligibility_message":
                eligibility[
                    "message"
                ],

            "available_income":
                eligibility[
                    "available_income"
                ],

            "maximum_affordable_emi":
                eligibility[
                    "maximum_affordable_emi"
                ],

            "monthly_emi":
                emi_result[
                    "monthly_emi"
                ],

            "total_interest":
                emi_result[
                    "total_interest"
                ],

            "total_payment":
                emi_result[
                    "total_payment"
                ]
        })


    db.commit()


    # --------------------------------------------------
    # SORT BY MATCH SCORE
    # --------------------------------------------------

    results.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )


    return {

        "profile_id":
            profile.id,

        "loan_type_id":
            loan_type.id,

        "loan_type":
            loan_type.name,

        "collateral_status":
            loan_type.collateral_status,

        "asset_type":
            loan_type.asset_type,

        "requested_amount":
            float(profile.loan_amount),

        "requested_tenure":
            profile.tenure,

        "banks":
            results
    }


# ==================================================
# EMI CALCULATOR
# ==================================================

@app.get("/emi/{profile_id}/{bank_id}")
def calculate_bank_emi(
    profile_id: int,
    bank_id: int,
    db: Session = Depends(get_db)
):

    profile = db.query(LoanProfile).filter(
        LoanProfile.id == profile_id
    ).first()

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Loan profile not found"
        )


    bank = db.query(Bank).filter(
        Bank.id == bank_id
    ).first()

    if not bank:

        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )


    result = calculate_emi(

        float(profile.loan_amount),

        float(bank.interest_rate),

        profile.tenure
    )


    simulation = Simulation(

        profile_id=profile.id,

        loan_amount=profile.loan_amount,

        tenure=profile.tenure,

        interest_rate=bank.interest_rate,

        emi=result["monthly_emi"],

        readiness_score=0
    )


    db.add(simulation)

    db.commit()


    processing_fee_amount = (

        float(profile.loan_amount)

        * float(bank.processing_fee)

        / 100
    )


    return {

        "profile_id":
            profile.id,

        "bank_id":
            bank.id,

        "bank_name":
            bank.name,

        "loan_amount":
            float(profile.loan_amount),

        "interest_rate":
            float(bank.interest_rate),

        "processing_fee":
            float(bank.processing_fee),

        "processing_fee_amount":
            round(
                processing_fee_amount,
                2
            ),

        "tenure":
            profile.tenure,

        "monthly_emi":
            result[
                "monthly_emi"
            ],

        "total_interest":
            result[
                "total_interest"
            ],

        "total_payment":
            result[
                "total_payment"
            ]
    }


# ==================================================
# GET REQUIRED DOCUMENTS
# ==================================================

@app.get("/documents/{bank_id}")
def get_bank_documents(
    bank_id: int,
    db: Session = Depends(get_db)
):

    bank = db.query(Bank).filter(
        Bank.id == bank_id
    ).first()

    if not bank:

        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )


    documents = db.query(BankDocument).filter(
        BankDocument.bank_id == bank_id
    ).all()


    return {

        "bank_id":
            bank.id,

        "bank_name":
            bank.name,

        "documents": [

            {

                "document_id":
                    document.id,

                "document_name":
                    document.document_name,

                "description":
                    document.description
            }

            for document in documents
        ]
    }


# ==================================================
# DOCUMENT SUBMISSION SCHEMAS
# ==================================================

class DocumentItem(BaseModel):

    document_name: str

    file_name: str


class DocumentSubmissionRequest(BaseModel):

    documents: list[DocumentItem]


# ==================================================
# SUBMIT DOCUMENTS
# ==================================================

@app.post(
    "/submit-documents/{profile_id}/{bank_id}"
)
def submit_documents(
    profile_id: int,
    bank_id: int,
    request: DocumentSubmissionRequest,
    db: Session = Depends(get_db)
):

    profile = db.query(LoanProfile).filter(
        LoanProfile.id == profile_id
    ).first()

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Loan profile not found"
        )


    bank = db.query(Bank).filter(
        Bank.id == bank_id
    ).first()

    if not bank:

        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )


    if not request.documents:

        raise HTTPException(
            status_code=400,
            detail="No documents were submitted"
        )


    required_documents = db.query(
        BankDocument
    ).filter(
        BankDocument.bank_id == bank_id
    ).all()


    required_names = {

        document.document_name

        for document in required_documents
    }


    submitted_names = {

        document.document_name

        for document in request.documents
    }


    missing_documents = (
        required_names -
        submitted_names
    )


    if missing_documents:

        raise HTTPException(

            status_code=400,

            detail={

                "message":
                    "Some required documents are missing",

                "missing_documents":
                    list(missing_documents)
            }
        )


    for submitted_document in request.documents:

        document_submission = DocumentSubmission(

            profile_id=profile_id,

            bank_id=bank_id,

            document_name=(
                submitted_document.document_name
            ),

            file_name=(
                submitted_document.file_name
            ),

            status="SUBMITTED"
        )


        db.add(document_submission)


    db.commit()


    return {

        "profile_id":
            profile_id,

        "bank_id":
            bank_id,

        "bank_name":
            bank.name,

        "total_documents":
            len(request.documents),

        "status":
            "SUBMITTED",

        "next_step":
            "Simulated document verification"
    }


# ==================================================
# SIMULATED DOCUMENT VERIFICATION
# ==================================================

@app.post(
    "/verify-documents/{profile_id}/{bank_id}"
)
def verify_documents(
    profile_id: int,
    bank_id: int,
    db: Session = Depends(get_db)
):

    profile = db.query(LoanProfile).filter(
        LoanProfile.id == profile_id
    ).first()

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Loan profile not found"
        )


    bank = db.query(Bank).filter(
        Bank.id == bank_id
    ).first()

    if not bank:

        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )


    submissions = db.query(
        DocumentSubmission
    ).filter(

        DocumentSubmission.profile_id ==
            profile_id,

        DocumentSubmission.bank_id ==
            bank_id
    ).all()


    if not submissions:

        raise HTTPException(

            status_code=400,

            detail=
                "No submitted documents found"
        )


    verified_count = 0


    for submission in submissions:

        # --------------------------------------------------
        # DEMO VERIFICATION
        # --------------------------------------------------
        # This is NOT real document authentication.
        # It only simulates successful verification
        # for the hackathon demonstration.

        if submission.file_name:

            submission.status = "VERIFIED"

            submission.verified_at = (
                datetime.now()
            )

            verified_count += 1

        else:

            submission.status = "NEEDS_REVIEW"


    db.commit()


    overall_status = "VERIFIED"


    if verified_count < len(submissions):

        overall_status = "NEEDS_REVIEW"


    return {

        "profile_id":
            profile_id,

        "bank_id":
            bank_id,

        "bank_name":
            bank.name,

        "overall_status":
            overall_status,

        "verified_documents":
            verified_count,

        "total_documents":
            len(submissions),

        "documents": [

            {

                "document_name":
                    submission.document_name,

                "file_name":
                    submission.file_name,

                "status":
                    submission.status,

                "verified_at":
                    submission.verified_at
            }

            for submission in submissions
        ],

        "notice": (
            "This is a simulated verification for the "
            "LoanSaathi AI hackathon demo. "
            "No real document authenticity check is performed."
        )
    }


# ==================================================
# DOCUMENT STATUS
# ==================================================

@app.get(
    "/document-status/{profile_id}/{bank_id}"
)
def get_document_status(
    profile_id: int,
    bank_id: int,
    db: Session = Depends(get_db)
):

    profile = db.query(LoanProfile).filter(
        LoanProfile.id == profile_id
    ).first()

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Loan profile not found"
        )


    bank = db.query(Bank).filter(
        Bank.id == bank_id
    ).first()

    if not bank:

        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )


    submissions = db.query(
        DocumentSubmission
    ).filter(

        DocumentSubmission.profile_id ==
            profile_id,

        DocumentSubmission.bank_id ==
            bank_id
    ).all()


    if not submissions:

        return {

            "profile_id":
                profile_id,

            "bank_id":
                bank_id,

            "bank_name":
                bank.name,

            "overall_status":
                "NOT_SUBMITTED",

            "documents":
                []
        }


    verified_count = sum(

        1

        for submission in submissions

        if submission.status == "VERIFIED"
    )


    review_count = sum(

        1

        for submission in submissions

        if submission.status == "NEEDS_REVIEW"
    )


    submitted_count = sum(

        1

        for submission in submissions

        if submission.status == "SUBMITTED"
    )


    if review_count > 0:

        overall_status = "NEEDS_REVIEW"

    elif verified_count == len(submissions):

        overall_status = "VERIFIED"

    else:

        overall_status = "UNDER_REVIEW"


    return {

        "profile_id":
            profile_id,

        "bank_id":
            bank_id,

        "bank_name":
            bank.name,

        "overall_status":
            overall_status,

        "total_documents":
            len(submissions),

        "verified_documents":
            verified_count,

        "submitted_documents":
            submitted_count,

        "needs_review":
            review_count,

        "documents": [

            {

                "document_name":
                    submission.document_name,

                "file_name":
                    submission.file_name,

                "status":
                    submission.status,

                "submitted_at":
                    submission.submitted_at,

                "verified_at":
                    submission.verified_at
            }

            for submission in submissions
        ],

        "notice": (
            "Document verification status is simulated "
            "for the hackathon demo."
        )
    }