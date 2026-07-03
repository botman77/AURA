from dataclasses import dataclass
from types import MappingProxyType
from collections.abc import Callable
import pandas as pd
class ColumnConfig:

        # -----------------------
    # AHD Columns 1
    # -----------------------
    AHD_COLUMNS = [
        "State",
        "LGA",
        "Facility Name",
        "Facility Id (Datim)",
        "Patient Identifier",
        "Hospital Number",
        "Sex",
        "Date Of Birth (yyyy-mm-dd)",
        "Age",
        "Current Weight",
        "Date of HIV diagnosis",
        "ART start date",
        "Previous ART Status",
        "Date of Previous ART Status",
        "Current Status",
        "Current Status Date",
        "Current Viral Load",
        "Date of Current Viral Load Result",
        "Viral Load Indication",
        "Date of Repeat Viral Load - Post EAC VL Sample collected (yyyy-",
        "Repeat Viral load result (c/ml)- POST EAC",
        "Date of Repeat Viral load result- POST EAC VL",
        "Category",
        "Date of last visit",
        "WHO Staging",
        "Disease Conditions",
        "Presenting symptoms at screening",
        "AHD Status",
        "Visitect CD4 Count",
        "Date of CD4 Count",
        "CD4 type",
        "Cryptococcal Antigen",
        "Date of Cryptococcal Antigen",
        "TB_LAM",
        "Date of TB_LAM",
        "Serum crAg",
        "Date of Serum crAg",
        "CSF crAg",
        "Date of CSF crAg",
        "Treatment Date",

        ]
    
    # -----------------------
    # BIOMETRIC Columns 2
    # -----------------------
    BIOMETRIC_COLUMNS = [
        "State",
        "LGA",
        "Facility",
        "Patient ID",
        "Hospital Number",
        "Date Base Biometrics Enrolled (yyyy-mm-dd)",
        "Number of Base Fingerprint Captured",
        "Date of 1st Biometric Recapture",
        "Number of 1st Biometric Recaptured Fingerprints",
        "Baseline Match Perfect",
        "Baseline Match Imperfect",
        "Baseline Match No-Match",
        "Date of 2nd Biometric Recapture",
        "Number of 2nd Recapture Fingerprints Captured",
        "Recapture Match Perfect",
        "Recapture Match Imperfect",
        "Recapture Match No-Match",
        "Date of 3rd Biometric Recapture",
        "Number of 3rd Recapture Fingerprints Captured",
        "3rd Recapture Match Perfect",
        "3rd Recapture Match Imperfect",
        "3rd Recapture Match No-Match",
        "Date of last Recapture",
        "Number of Recapture Done",
        "Date Base Fingerprint Replaced",

    ]

    # -----------------------
    # CLIENT_VERIFICATION Columns 3
    # -----------------------
    CLIENT_VERIFICATION_COLUMNS = [
        "State",
        "Facility Name",
        "Serial Enrollment No",
        "Patient Id",
        "Hospital Number",
        "Date of Observation",
        "Indication For Client Verification",
        "Date Of Attempt",
        "No of Verfication Attempts",
        "Verification Attempts",
        "Outcome",
        "DSD Model",
        "Comment",
        "Date Returned To Care",
        "Referred To",
        "Discontinued",
        "Date of Discontinuation",
        "Reason For Discontinuation",
        "No initial fingerprint was captured",
        "Duplicated demographic and clinical variables",
        "Last clinical visit is over 15 months prior",
        "Incomplete visit data on the care card or pharmacy forms or EMR",
        "Records of repeated clinical encounters, with no fingerprint recapture.",
        "Long intervals between ARV pick-ups (pick-ups more than one year apart in the same facility)",
        "Same sex, DOB and ART start date",
        "Consistently had drug pickup by proxy without viral load sample collection for two quarters",
        "Records with same services e.g ART start date and at least 3 consecutive last ART pickup dats, VL result etc",
        "Others",

    ]
    

    # -----------------------
    # CLINIC_DATA Columns 4
    # -----------------------
    CLINIC_DATA_COLUMNS = [
        "S/n",
        "Facility",
        "Datim Id",
        "Patient Id",
        "Hospital Number",
        "Date Visit",
        "Clinic Stage",
        "Function Status",
        "TB Status",
        "Body Weight (kg)",
        "Height (cm)",
        "BP (mmHg)",
        "Systolic",
        "Diastolic",
        "Pregnant Status",
        "Next Appointment",

    ]

    
    # -----------------------
    # EAC Columns 5
    # -----------------------
    EAC_COLUMNS = [
        "State",
        "L.G.A",
        "LGA Of Residence",
        "Facility Name",
        "DatimId",
        "Patient ID",
        "Hospital Number",
        "Unique Id",
        "Sex",
        "Date Birth (yyyy-mm-dd)",
        "ART Start Date (yyyy-mm-dd)",
        "Regimen at ART Start",
        "Date of start of Regimen before unsuppressed Viral Load Result",
        "Regimen before unsuppression",
        "Regimen Line before  unsuppression",
        "Last Pickup Date before  unsuppressed Viral Load Result",
        "Month of ARV Refill of the last pick up date before  unsuppressed Viral Load Result",
        "Date of Viral Load Sample Collection of unsuppressed Viral Load Result",
        "Recent Unsuppressed Viral Load Result",
        "Date of Unsuppressed Viral Load Result",
        "Unsuppressed Viral Load Result Indication",
        "Date of commencement of 1st EAC (yyyy-mm-dd)",
        "Date of  1st EAC Session Completed",
        "Method of 1st  EAC Session",
        "Date of commencement of 2nd  EAC (yyyy-mm-dd)",
        "Date of  2nd EAC Session Completed",
        "Method of 2nd  EAC Session",
        "Date of commencement of 3rd   EAC (yyyy-mm-dd)",
        "Date of  3rd EAC Session Completed",
        "Method of 3rd EAC Session",
        "Date of commencement of Extended EAC (yyyy-mm-dd)",
        "Date of  Extended EAC Session Completed",
        "Method of Extended EAC Session",
        "Number of EAC Sessions Completed",
        "Date of Repeat Viral Load - Post EAC VL Sample collected (yyyy-mm-dd)",
        "Repeat Viral load result (c/ml)- POST EAC",
        "Date of Repeat Viral load result- POST EAC VL",
        "Referred to Switch Committee?",
        "Eligible for Switch?",
        "Date of Repeat Viral Load - Post switch EAC VL Sample collected (yyyy-mm-dd)",
        "Repeat Viral load result (c/ml)- Post Switch EAC",
        "Date of Repeat Viral load result- Post Switch EAC VL",
        "Method of post switch EAC Session",
        "Referred to Switch Committee? (Post switch EAC)",
        "Date Referred to Switch Committed (Post switch EAC)",
        "Eligible for Switch? (Post switch EAC)",
        "Date Switched",
        "Start date of Switched Regimen",
        "Switched ART Regimen Line",
        "Switched ART Regimen",
        "Case Manager",

    ]

    
    # -----------------------
    # FAMILY_INDEX_TESTING Columns 6
    # -----------------------
    FAMILY_INDEX_TESTING_COLUMNS = [
        "State",
        "LGA",
        "Facility",
        "Facility Id (Datim)",
        "Index Client Surname",
        "Index Client Other Names",
        "Index client code/unique ID",
        "Date of birth",
        "Age",
        "Sex",
        "Marital Status",
        "Date confirmed HIV positive",
        "Date enrolled into HIV care",
        "Index client entry point",
        "Client Category",
        "Recency testing",
        "Date offered index testing",
        "Accepted Index Testing",
        "Date of Elicitation",
        "Index Contact ID",
        "Index Contact's Age",
        "Index Contact's Sex",
        "Index Contact's Phone number",
        "Index Contact's Address",
        "Relationship of contact to index",
        "Type of contact",
        "History of IPV?",
        "Mode of Notification",
        "Counseling, Referral and Support services",
        "Attempts",
        "HIV Test Status",
        "HIV Test Result",
        "Date of HTS (dd-mm-yyyy)",
        "Date linked to Treatment & Care",
        "Unique ART number (UAN)",
        "Date Enrolled in OVC",
        "OVC_Id",

    ]

    
    # -----------------------
    # HTS Columns 7
    # -----------------------
    HTS_COLUMNS = [
        "S/No",
        "Facility Id (Datim)",
        "Facility",
        "Client Code",
        "Patient ID",
        "First Name",
        "Surname",
        "Other Names",
        "Sex",
        "Age",
        "Date Of Birth (yyyy-mm-dd)",
        "Phone Number",
        "Marital Status",
        "Client Address",
        "LGA of Residence",
        "State Of Residence",
        "Education",
        "Occupation",
        "Date of Visit (yyyy-mm-dd)",
        "First Time Visit",
        "Entry Point",
        "Index Client",
        "Previously Tested",
        "Target Group",
        "Referred From",
        "Testing Setting",
        "Modality",
        "Counseling Type",
        "Pregnancy/Breastfeeding Status",
        "Index Type",
        "Previous Date Tested HTS",
        "Previous HTS Test Result",
        "HTS Count",
        "Final HIV Test Result",
        "Patient UUID",
        "Date Of HIV Testing (yyyy-mm-dd)",
        "Opt Out of RTRI?",
        "Recency Id",
        "Recency Test Type",
        "Recency Test Date (yyyy-mm-dd)",
        "Recency Interpretation",
        "Recency Viral Load Sample Collection Date",
        "Recency Viral Load Confirmation Result",
        "Recency Viral Load Result Received Date (yyyy-mm-dd)",
        "Final Recency Result",
        "Syphilis Test Result",
        "Hepatitis B Result",
        "Hepatitis C Result",
        "CD4 Type",
        "CD4 Test Result",
        "Source",
        "Risk Score",
        "Referred for STI",
        "Tester Code",
        "Prep Offered",
        "Prep Accepted",
        "Number of condoms given",
        "Ml Score",
        "Ml Status",
        "HTS Latitude",
        "HTS Longitude",

    ]

    
    # -----------------------
    # LABORATORY Columns 8
    # -----------------------
    LABORATORY_COLUMNS = [
        "S/No",
        "Facility Id",
        "Facility Name",
        "DATIM Id",
        "Patient Id",
        "Hospital Num",
        "Test",
        "Date Sample Collected (yyyy-mm-dd)",
        "Result",
        "Date  Result Received  (yyyy-mm-dd)",

    ]

    
    # -----------------------
    # LONGITUDINAL_PREP Columns 9
    # -----------------------
    LONGITUDINAL_PREP_COLUMNS = [
        "State",
        "LGA",
        "Facility Id",
        "Facility Name",
        "DATIM Id",
        "Patient Identifier",
        "Hospital Number",
        "Sex",
        "Age",
        "Date Of Birth (yyyy-mm-dd)",
        "Marital Status",
        "Pregnancy Status",
        "LGA of Residence",
        "State Of Residence",
        "Education",
        "Occupation",
        "Date Screened for PrEP",
        "Eligible for PrEP",
        "Offered PrEP",
        "Willing to Commence PREP",
        "Accepted to Commence PrEP",
        "Reasons for Declining PrEP",
        "Weight",
        "Height",
        "Pulse",
        "Temperature",
        "Respiratory Rate",
        "Systolic BP",
        "diastolic BP",
        "History of Drug-Drug Interactions",
        "Population Type",
        "Visit Type",
        "Date Prep Given",
        "PrEP Type",
        "PrEP Regimen",
        "Regimen Duration / Days of Refill",
        "Other Drugs",
        "Adherence Level",
        "Next Appointment",
        "Risk Reduction Services",
        "Noted Side Effects",
        "Date of Hepatitis Test",
        "Hepatitis Result",
        "Date ot Syphilis Test",
        "Syphilis Result",
        "Date of HIV Test",
        "HIV Test Result",
        "Date of Syndromic STI",
        "Syndromic STI Screening",
        "Date of  Liver Function Test",
        "Liver Function Test Result",
        "Date of  HBsAG",
        "HBsAG Result",
        "Date of  HB/PCV",
        "HB/PCV Result",
        "Date of  WBC",
        "WBC Result",
        "Urinalysis",
        "Date of Urinalysis",
        "Date of Current AST",
        "Current AST",
        "Date of Current Creatinine",
        "Current Creatinine",
        "Date of Current Chest Xray",
        "Current Chest Xray",
        "Date of Current Lipid Profile",
        "Current Lipid Profile",
        "PrEP Discontinuation Type",
        "Reasons for discontinuation/Stopped",
        "Date of Discontinuation/stopped",
        "Date Of HIV Enrollment (yyyy-mm-dd)",
        "Other Tests Done",
        "Date of Other test Done",
        "Status",
        "Date of Adverse Events",
        "Adverse Events",
        "Notes",

    ]

    
    # -----------------------
    # PATIENT_LINELIST Columns 10
    # -----------------------
    PATIENT_LINELIST_COLUMNS = [
        "State",
        "LGA",
        "Facility Name",
        "Datim Id",
        "Patient Id",
        "Hospital Num",
        "Unique ID",
        "First Name",
        "Last Name",
        "Other Names",
        "Date Of Birth (yyyy-mm-dd)",
        "Age",
        "Sex",
        "Marital Status",
        "Education",
        "Occupation",
        "State of Residence",
        "Lga of Residence",
        "Archived",
        "Care Entry Point",
        "Date of Confirmed HIV Test (yyyy-mm-dd)",
        "Date of Registration(yyyy-mm-dd)",
        "Status at Registration",
        "ART Start Date (yyyy-mm-dd)",
        "Baseline CD4",
        "Baseline CD4p",
        "Systolic BP",
        "Diastolic BP",
        "Baseline Weight (kg)",
        "Baseline Height (cm)",
        "Baseline Clinic Stage",
        "Baseline Functional Status",
        "Current Status",
        "Date Current Status (yyyy-mm-dd)",
        "Current Weight (kg)",
        "Current Height (cm)",
        "Current Systolic BP",
        "Current Diastolic BP",
        "Adherence",
        "First Regimen Line",
        "First Regimen",
        "Current Regimen Line",
        "Current Regimen",
        "Date Substituted/Switched (yyyy-mm-dd)",
        "Date of Last Refill",
        "Last Refill Duration (days)",
        "Date of Next Refill (yyyy-mm-dd)",
        "DSD Type",
        "Date Devolved (yyyy-mm-dd)",
        "Last Clinic Stage",
        "Date of Last Clinic (yyyy-mm-dd)",
        "Date of Next Clinic (yyyy-mm-dd)",
        "Date of Sample Collection",
        "Last Viral Load",
        "Date of Last Viral Load (yyyy-mm-dd)",
        "Viral Load Indication",
        "Case-manager",

    ]

    
    # -----------------------
    # PHARMACY Columns 11
    # -----------------------
    PHARMACY_COLUMNS = [
        "S/No",
        "Facility Name",
        "DATIM Id",
        "Patient Id",
        "Hospital Num",
        "Date Visit(yyyy-mm-dd)",
        "Regimen Line",
        "Regimens(Include supported Drugs)",
        "Refill Period",
        "MMD_Type",
        "Next Appointment (yyyy-mm-dd)",
        "DSD Model",

    ]

    
    # -----------------------
    # PMTCT HTS Columns 12
    # -----------------------
    PMTCT_HTS_COLUMNS = [
        "S/No",
        "State",
        "LGA",
        "Facility",
        "Patient ID",
        "Mother's Hospital Num",
        "Age",
        "Marital Status",
        "ANC Setting",
        "Point of Entry",
        "Modality",
        "Date of registration in index pregnancy",
        "Gestational Age (Weeks) @ First ANC visit",
        "Gravida",
        "Parity",
        "Date Tested for HIV",
        "HIV Test Result",
        "Date Tested for Hepatitis B",
        "Hepatitis B Test Result",
        "Date Tested for Hepatitis C",
        "Hepatitis C Test Result",
        "Syphillis Test Result",
        "If Recency Testing Opt In",
        "Recency Test Type",
        "Recency Interpretation",
        "Viral Load Sample Collection Date",
        "Viral Load Confirmation Result",
        "Final Recency Result",
        "Date Of Maternal Retesting",
        "Maternal Retesting Result",
        "Mother''s ART Start Date",
        "Previously Known HIV +Ve Status",
        "Facility Enrolled In",
        "Mother''s Unique ID",
        "Linked to Syphilis Treatment",

    ]


    
    # -----------------------
    # PMTCT Maternal Cohort Columns 13
    # -----------------------
    PMTCT_MATERNAL_COHORT_COLUMNS = [
        "State",
        "LGA",
        "Facility",
        "Patient ID",
        "Mother''s Hospital Number",
        "Mother''s Unique ID",
        "Mother''s Date of Birth",
        "Age",
        "Marital Status",
        "ANC Setting",
        "Modality",
        "Point of Entry",
        "Date of Initial Visit",
        "Date of Index ANC Registration",
        "LMP Date",
        "Gestational Age (Weeks) @ First ANC visit",
        "Gravida",
        "Parity",
        "PCV @ANC registration",
        "Hepatitis B Test Result",
        "Treated for Hepatitis B",
        "Syphilis Test Result",
        "Treated for Syphilis",
        "TB screening Status",
        "Mother''s ART Start Date",
        "Timing of ART initiation in mother",
        "Current Pregnancy Status",
        "GA at last visit (weeks)",
        "Mother''s Current ART Status",
        "Visit Status",
        "Mother''s DSD Status",
        "Due Date for VL Sample collection @ 32 weeks",
        "Date for VL sample collection @ 32 weeks",
        "VL result at 32-36 weeks GA",
        "Date of VL result at 32-36 weeks GA",
        "Current Viral load Result",
        "Date of Current VL",
        "Date of Delivery",
        "Place of Delivery",
        "Mode of Delivery",
        "Fetal outcome (Child status)",
        "Child''s hospital ID number",
        "Sex - Child",
        "Birth Weight",
        "Date of ARV Prophylaxis Commencemment",
        "Type of Prophylaxis (ePNP or regular)",
        "Date of CTX (Cotrimoxazole)",
        "Current infant feeding options",
        "Date of First DNA PCR Sample collection",
        "Result of first DNA PCR test",
        "Date first DNA PCR result was received",
        "Date of Second DNA PCR test sample collection",
        "Result of second DNA PCR test",
        "Date second DNA PCR result was received",
        "Date of third DNA PCR test sample collection",
        "Result of third DNA PCR test",
        "Date third DNA PCR result was received",
        "Date of fourth DNA PCR test sample collection",
        "Result of fourth DNA PCR test",
        "Date fourth DNA PCR result was received",
        "Date of confirmatory DNA PCR test sample collection",
        "Result of confirmatory DNA PCR test",
        "Date confirmatory DNA PCR result was received",
        "Date of Child Final Outcome test",
        "Result (Child Final Outcome)",
        "Child''s ART Start Date",
        "Child Unique ID",

    ]


    
    # -----------------------
    # PREP Columns 14
    # -----------------------
    PREP_COLUMNS = [
        "Facility Id (Datim)",
        "State",
        "LGA",
        "Facility Name",
        "Patient Identifier",
        "Hospital Number",
        "Sex",
        "Age",
        "Date Of Birth (yyyy-mm-dd)",
        "Phone Number",
        "Marital Status",
        "LGA of Residence",
        "State Of Residence",
        "Education",
        "Occupation",
        "Population Type",
        "Visit Type",
        "Date Screened for PrEP",
        "Date Eligible for PrEP",
        "Date offered PrEP",
        "Date willing to commence PrEP",
        "Eligible for PrEP",
        "Offered PrEP",
        "Willing to Commence PREP",
        "Accepted to Commence PrEP",
        "Reasons for Declining PrEP",
        "Date Of Registration (yyyy-mm-dd)",
        "Date Of Commencement (yyyy-mm-dd)",
        "Baseline Regimen",
        "Prep Type",
        "Previous clinic PrEP Type",
        "Prep Distribution Setting",
        "Baseline Systolic bp",
        "Baseline Diastolic bp",
        "Baseline Weight (kg)",
        "Baseline Height (cm)",
        "Baseline Creatinine",
        "Baseline Hepatitis B",
        "Baseline Hepatitis C",
        "HIV status at PrEP Initiation",
        "Baseline Urinalysis",
        "Baseline Urinalysis Date",
        "Baseline Liver Function Test",
        "Baseline Liver Function Test Date",
        "Baseline AST",
        "Baseline ALT",
        "Baseline HBsAG",
        "Baseline HB/PCV",
        "Baseline WBC",
        "Baseline Chest Xray",
        "Baseline Lipid Profile",
        "Current Regimen",
        "Previous clinic Visit Regimen",
        "Drug refill period (duration)",
        "Current Prep Type",
        "Current Prep Distribution Setting",
        "Date Of Last Pickup (yyyy-mm-dd)",
        "Date of Previous Visit",
        "Previous Status",
        "Previous Status Date",
        "Current Status",
        "Date Of Current Status (yyyy-mm-dd)",
        "Current Systolic bp",
        "Current Diastolic bp",
        "History of Drug-Drug Interactions",
        "Current Weight (kg)",
        "Current Height (cm)",
        "Current HIV Status",
        "Date of Current HIV Status (yyyy-mm-dd)",
        "Current Urinalysis",
        "Date of Current Urinalysis",
        "Date of Current ALT",
        "Current ALT",
        "Date of Current HBsAG",
        "Current HBsAG",
        "Date of Current HB/PCV",
        "Current HB/PCV",
        "Date of Current WBC",
        "Current WBC",
        "Date of Current Liver Function Test",
        "Current Liver Function Test",
        "Date of Current AST",
        "Current AST",
        "Date of Current Creatinine",
        "Current Creatinine",
        "Date of Current Chest Xray",
        "Current Chest Xray",
        "Date of Current Lipid Profile",
        "Current Lipid Profile",
        "Pregnancy Status",
        "PrEP Discontinuation Type",
        "Reasons for discontinuation/Stopped",
        "Date of Discontinuation/Stopped",
        "Date Of HIV Enrollment (yyyy-mm-dd)",
        "Service Provider",
        "Date of Adverse Events",
        "Adverse Events",

        ]
    
    
    # -----------------------
    # RADET Columns 15
    # -----------------------
    RADET_COLUMNS = [
        "S/No.",
        "State",
        "L.G.A",
        "LGA Of Residence",
        "Facility Name",
        "DatimId",
        "Patient ID",
        "NDR Patient Identifier",
        "Hospital Number",
        "Unique Id",
        "Household Unique No",
        "OVC Unique ID",
        "Sex",
        "Target group",
        "Current Weight (kg)",
        "Pregnancy Status",
        "Date of Birth (yyyy-mm-dd)",
        "Age",
        "Care Entry Point",
        "Date of Registration",
        "Enrollment  Date (yyyy-mm-dd)",
        "ART Start Date (yyyy-mm-dd)",
        "Last Pickup Date (yyyy-mm-dd)",
        "Months of ARV Refill",
        "Regimen Line at ART Start",
        "Regimen at ART Start",
        "Date of Start of Current ART Regimen",
        "Current Regimen Line",
        "Current ART Regimen",
        "Clinical Staging at Last Visit",
        "Date of Last CD4 Count",
        "Last CD4 Count",
        "Date of Viral Load Sample Collection (yyyy-mm-dd)",
        "Date of Current ViralLoad Result Sample (yyyy-mm-dd)",
        "Current Viral Load (c/ml)",
        "Date of Current Viral Load (yyyy-mm-dd)",
        "Viral Load Indication",
        "Viral Load Eligibility Status",
        "Date of Viral Load Eligibility Status",
        "Current ART Status",
        "Date of Current ART Status",
        "Client Verification Outcome",
        "Cause of Death",
        "VA Cause of Death",
        "Previous ART Status",
        "Confirmed Date of Previous ART Status",
        "ART Enrollment Setting",
        "Date of TB Screening (yyyy-mm-dd)",
        "TB Screening Type",
        "CAD Score",
        "TB status",
        "Date of TB Sample Collection (yyyy-mm-dd)",
        "TB Diagnostic Test Type",
        "Date of TB Diagnostic Result Received (yyyy-mm-dd)",
        "TB Diagnostic Result",
        "Date of Additional TB Diagnosis Result using XRAY (for client with negative lab results with CAD score of 40 & above)",
        "Additional TB Diagnosis Result using XRAY (for client with negative lab results with CAD score of 40 & above)",
        "Date of Start of TB Treatment (yyyy-mm-dd)",
        "TB Type (new, relapsed etc)",
        "Date of Completion of TB Treatment (yyyy-mm-dd)",
        "TB Treatment Outcome",
        "Eligible for TPT",
        "Date of TPT Start (yyyy-mm-dd)",
        "TPT Type",
        "TPT Completion date (yyyy-mm-dd)",
        "TPT Completion status",
        "Date of commencement of EAC (yyyy-mm-dd)",
        "Number of EAC Sessions Completed",
        "Date of last EAC Session Completed",
        "Date of Extended EAC Completion (yyyy-mm-dd)",
        "Date of Repeat Viral Load - Post EAC VL Sample collected (yyyy-mm-dd)",
        "Repeat Viral load result (c/ml)- POST EAC",
        "Date of Repeat Viral load result- POST EAC VL",
        "Date of devolvement",
        "Model devolved to",
        "Date of current DSD",
        "Current DSD model",
        "Current DSD Outlet",
        "Date of Return of DSD Client to Facility (yyyy-mm-dd)",
        "Screening for Chronic Conditions",
        "Co-morbidities",
        "Date of Cervical Cancer Screening (yyyy-mm-dd)",
        "Cervical Cancer Screening Type",
        "Cervical Cancer Screening Method",
        "Result of Cervical Cancer Screening",
        "Date of Precancerous Lesions Treatment (yyyy-mm-dd)",
        "Precancerous Lesions Treatment Methods",
        "Date Biometrics Enrolled (yyyy-mm-dd)",
        "Number of Fingers Captured",
        "Date Biometrics Recapture (yyyy-mm-dd)",
        "Number of Fingers Recaptured",
        "Case Manager",

    ]


    
    # -----------------------
    # TB_LONGITUDINAL Columns 16
    # -----------------------
    TB_LONGITUDINAL = [
        "State",
        "LGA",
        "Facility",
        "Patient ID",
        "Hospital Number",
        "Unique Id",
        "Sex",
        "Date of birth",
        "Age",
        "ART Start Date",
        "Date of Last Visit",
        "Date of TB Screening",
        "TB Screening Type",
        "TB Status",
        "CAD Score",
        "Date of TB Sample Collection (yyyy-mm-dd)",
        "Date of Specimen sent",
        "Type of specimen",
        "TB Diagnostic Evaluation",
        "Date of TB Diagnostic Evaluation",
        "TB Diagnostic Test Type",
        "Date Result Received",
        "TB Diagnostic Result",
        "Date of Additional TB Diagnosis Result using XRAY (for client with negative lab results with CAD score of 40 & above)",
        "Additional TB Diagnosis Result using XRAY (for client with negative lab results with CAD score of 40 & above)",
        "Clinically Evaluated",
        "Date of Clinical Evaluation",
        "Clinical evaluation result",
        "TB Type (new, relapsed etc)",
        "Date of TB Treatment",
        "TB Treatment Outcome",
        "Date TB Treatment Outcome",
        "Eligible for TPT",
        "Contraindications for TPT",
        "Contraindication Type",
        "Date of TPT Start (yyyy-mm-dd)",
        "TPT Type",
        "TPT completion status",
        "TPT completion date",
        "Weight At Start TPT",

    ]


    # -----------------------
    # REPORT WITHOUT STATE
    # -----------------------
    REPORTS_WITHOUT_STATE = [
        "Biometric Data",
        "Clinic Data Report",
        "HTS Report",
        "Laboratory Data",
        "Pharmacy Data",
    ]

      
    report_name_map = {

        "AHD Report": "AHD",

        "Biometric": "Biometric Data",

        "Client Verification Report":
            "Client Verification",

        "Clinic Data Report":
            "Clinic Data",

        "EAC Report":
            "EAC",

        "Family Index Testing Report":
            "Family Index Testing",

        "HTS Report":
            "HTS",

        "Laboratory Data":
            "Laboratory",

        "Longitudinal PrEP Report":
            "Longitudinal PrEP",

        "Patient List":
            "Patient List",

        "Pharmacy":
            "Pharmacy Data",

        "PMTCT HTS":
            "PMTCT HTS",

        "PMTCT Maternal Cohort":
            "PMTCT Maternal Cohort",

        "PrEP Cross Sectional":
            "PrEP Cross Sectional",

        "RADET":
            "RADET",

        "TB Longitudinal Report":
            "TB Longitudinal",
    }

    date_columns = [
            "Date of Registration", "Date of Birth (yyyy-mm-dd)",
            "Enrollment Date (yyyy-mm-dd)",
            "ART Start Date (yyyy-mm-dd)",
            "Last Pickup Date (yyyy-mm-dd)",
            "Date of Start of Current ART Regimen",
            "Date of Last CD4 Count",
            "Date of Viral Load Sample Collection (yyyy-mm-dd)",
            "Date of Current ViralLoad Result Sample (yyyy-mm-dd)",
            "Date of Current Viral Load (yyyy-mm-dd)",
            "Date of Viral Load Eligibility Status",
            "Date of Current ART Status",
            "Confirmed Date of Previous ART Status",
            "Date of TB Screening (yyyy-mm-dd)",
            "Date of TB Sample Collection (yyyy-mm-dd)",
            "Date of TB Diagnostic Result Received (yyyy-mm-dd)",
            "Date of Start of TB Treatment (yyyy-mm-dd)",
            "Date of Completion of TB Treatment (yyyy-mm-dd)",
            "Date of TPT Start (yyyy-mm-dd)",
            "TPT Completion date (yyyy-mm-dd)",
            "Date of commencement of EAC (yyyy-mm-dd)",
            "Date of last EAC Session Completed",
            "Date of Extended EAC Completion (yyyy-mm-dd)",
            "Date of Repeat Viral Load - Post EAC VL Sample collected (yyyy-mm-dd)",
            "Date of Repeat Viral load result- POST EAC VL",
            "Date of devolvement",
            "Date of current DSD",
            "Date of Return of DSD Client to Facility (yyyy-mm-dd)",
            "Date Biometrics Enrolled (yyyy-mm-dd)",
            "Date Biometrics Recapture (yyyy-mm-dd)"
    ]

    
    

    # -----------------------
    # STATEFACILITY NAME MAP
    # -----------------------
    STATE_FACILITY_MAP = {
        "Lagos State": [
            "Iba Primary Health Centre",
            "Nigerian Institute of Medical Research (NIMR)",
            "Ojo Primary Health Centre",
            "Oyem's Hospital",
            "Ahamadiyya Muslim Hospital",
            "Ajara Primary Health Centre",
            "Ajeromi General Hospital",
            "Akere Primary Health Centre",
            "Akerele Primary Health Centre",
            "All Souls Hospital",
            "Amukoko Primary Health Centre",
            "Apa Primary Health Centre",
            "Apapa General Hospital",
            "Badagry General Hospital",
            "Baruwa Primary Health Centre",
            "Coker Aguda Primary Health Centre",
            "DEETAB Hospital",
            "Dunia Hospital",
            "Ejire Primary Health Centre",
            "Faleti Medical Centre",
            "Gbagada General Hospital",
            "General Hospital Ijede",
            "General Hospital Ikorodu",
            "Harvey Road General Hospital",
            "Ibafon Primary Health Centre",
            "Iga Idugaran Primary Health Centre",
            "Ijanikin Primary Health Centre",
            "Ijora Primary Health Centre",
            "Ilado PHC",
            "Ketu Primary Health Centre",
            "Lagos General Hospital",
            "Lagos Island Maternity Hospital",
            "Lagos State Mainland Hospital",
            "Layeni Primary Health Centre",
            "Massey Street Children's Hospital",
            "MAYFAIR Medical Centre",
            "Mobonike Hospital",
            "Odunbaku Primary Health Centre",
            "Olojowon Primary Health Centre",
            "Onikan General Hospital",
            "Orile Agege General Hospital",
            "Powerline Primary Health Centre",
            "Promise Medical Centre",
            "Randle General Hospital",
            "RCCG-RedeemAid Programme Action Committee CSO (Lagos)",
            "Sacred Heart Clinic",
            "Sango Primary Health Centre",
            "Seme Primary Health Centre",
            "Shomolu GH",
            "Simpson Primary Health Centre",
            "St Raphael Divine Mercy Specialist Hospital",
            "St. Milla Hospital",
            "Sura Primary Health Centre",
            "Tolu Primary Health Centre",
            "Unita Hospital"


        ],
        "Akwa Ibom State": [
            "Mbiabong Primary Health Centre",
            "Mbak Etoi Primary Health Centre",
            "Ikot Ayan Ikono Primary Health Centre",
            "Oku Model Health Centre Uyo",
            "Ifa Atai Health Post",
            "Ikot Okubo Primary Health Centre",
            "Idoro Obio Health Centre",
            "Uyo Police Hospital",
            "University of Uyo Medical Centre",
            "Uyo Base Primary Health Centre",
            "University Teaching Hospital",
            "Uyo St Athanasius Medical Centre",
            "Ubong Abasi Specialist Clinic",
            "LifeCare Clinic",
            "Premier Medical Centre",
            "Sheltered Specialist Hospital",
            "Our Lady of Lourdes Infirmary",
            "St. Luke's Hospital Anua",
            "Gateway Hospital",
            "First Line Clinics and Surgery",
            "Esin Ufot Primary Health Centre",
            "Eyo Abasi Health Post",
            "Idua Assang Health Post",
            "St Patricks Clinic",
            "Priscon Clinic",
            "Oron Christ Victory Medical Centre",
            "Uwem Foundation Specialist Hospital",
            "Oron Operational Base Primary Health Centre",
            "Oron General Hospital (Iquita)",
            "Ekpene Ibia Primary Health Center",
            "Ibiaku Isshiet Primary Health Centre",
            "Ibiaku-Uruan Primary Health Centre",
            "Idu-Uruan Primary Health Centre",
            "Ikot Otoenyie Health Post",
            "Ituk Mbang Methodist General Hospital",
            "Mbiaya Comprehensive Health Centre",
            "Ndon Ebom Primary Health Center",
            "Nwaniba Primary Health Centre",
            "Use Primary Health Centre",
            "Etinan General Hospital",
            "Ekpene Obom QIC RH",
            "Ndon Utim Primary Health Centre",
            "Ikot Obio Inyang Primary Health Centre",
            "Etinan Primary Health Centre",
            "Nung Udoe Primary Health Centre",
            "Akpautong Mt. Camel Hospital",
            "Ikot Iko Health Centre or  Nung Oku Health Centre",
            "Ikot Obio Edim Health Centre",
            "Nung Udoe Model Primary Health Centre",
            "Eyo Okponung Primary Health Centre",
            "Eyofin Primary Health Centre",
            "Okopedi Primary Health Centre",
            "Oti Oro Primary Health Centre",
            "Mbokpu Oduobo Primary Health Centre",
            "Eweme Model Primary Health Centre",
            "Ima Abasi Maternity Home, Ekeya",
            "Okobo General Hospital",
            "Enwang Primary Health Centre",
            "Ebughu Primary Health Center",
            "Uda Health Centre",
            "Uyenghe Primary Health Centre",
            "Ibaka Primary Health Centre",
            "Ikot Akpa Ntuk Primary Health Centre",
            "Nsit Atai Primary Health Centre",
            "Ikot Edebe Health Centre",
            "Abiakpo Ikot Essien Health Centre",
            "Confidence Maternity_Health care Services",
            "Demak Clinic",
            "Ememobong Maternity",
            "Evergreen Medical Centre",
            "Ikot Ekpene General Hospital",
            "Ikot Ekpene Infectious Disease Hospital",
            "Ikot Ekpene Primary Health Centre",
            "Ikot Out Health Centre",
            "Ikot Udoe Health Centre",
            "West Itam Public Health Center",
            "Ntak Inyang Model Primary Health Center",
            "Ibom Specialist Hospital",
            "Ikot Andem Itam Primary Health Centre",
            "Mbak Atai Operational Base Primary Health Center",
            "Mary Slessor General Hospital",
            "Mbiabong Itam Health Center",
            "Ukpom-Ikono Primary Health Centre",
            "Nung Ukim Health Centre",
            "Ibiaku Primary Health Centre (BASE)",
            "Etip Ediene Primary Health Centre",
            "Ediene I Health Centre",
            "Ikono General Hospital",
            "Ikpe Ikot Nkon General Hospital",
            "Use Abat St. Theresa's Hospital",
            "Ntan Ibiono Eduwem Clinic",
            "Nsan Health Centre",
            "Ikpa Ikot Uneke Primary Health Centre",
            "Ikot Idaha Primary Health Centre",
            "Ikot Adaidem Primary Health Centre",
            "Ibiono Palmer Memorial Hospital",
            "Ibiono Handmaids Hospital",
            "Afaha Obong Primary Health Centre",
            "Ebom Primary Health Center",
            "Mercy Hospital",
            "Nto Edino Comprehensive Health Centre",
            "Obot Akara Primary Health Centre",
            "Nto Edino Primary Health Centre",
            "Ikot Utu Model Primary Health Centre",
            "Uduak Abasi Clinic",
            "Ukpom Abak General Hospital",
            "Mbia Obong Ikot Udofia Primary Health Centre",
            "Odoro Ikpe Operational Base",
            "Usuk Ibakasi Primary Health Centre",
            "Iwerre Health Centre",
            "Adiasim Health Centre",
            "Afaha Ikot Ebak Primary Health Centre",
            "Ekpenyong 1 Midim Atan Health Centre",
            "Ikot Akpan Effia Health Centre",
            "Ikot Ide Health Centre",
            "Ikpe Annang General Hospital",
            "Ikpe Annang Health Centre",
            "St. Mary's Hospital",
            "Ukana Cottage Hospital",
            "Ukana East Primary Health Centre",
            "Ukana Iba St Joseph's rehabilitation Center",
            "Urua Inyang Primary Health Centre",
            "Nto Etuk Udo Health Centre",
            "Etim Ekpo General Hospital",
            "Etim Ekpo Primary Health Centre",
            "Ikot Ebo Health Centre",
            "Utu Etim Ekpo Divine Love Hospital",
            "Effoi Primary Health Centre",
            "Oron Eket Comprehensive Health Centre",
            "Eket Immanuel General Hospital",
            "Ikot Ebak Poly Clinic",
            "Idung Assan Health Centre",
            "Ekpene Obo Cottage Hospital",
            "Uquo Primary Health Centre",
            "Iko Town Primary Health Centre",
            "Mkpanak Primary Health Center",
            "Iwuo Achang Health Post",
            "Ibeno Cottage Hospital",
            "Base Ikot Abasi Primary Health Centre",
            "Ikot Abasi General Hospital",
            "Afaha Effiong OP Base Model Primary Health Centre",
            "Mbiokporo I Model Primary Health Centre",
            "Nsit Ubium Primary Health Centre",
            "Akai Ubium Cottage Hospital",
            "Ikot Ekwere Model Primary Health Centre",
            "Ikot Ekpene Udo Cottage Hospital",
            "Onna Comprehensive Health Centre",
            "Base Abat Primary Health Centre",
            "Ikot Eko Ibon General Hospital",
            "Ikot Okoro General Hospital",
            "Ekparakwa Health Centre",
            "Ikot Akpan Essien Health Centre",
            "Oruk Anam Primary Health Centre",
            "Mkpat Enin Primary Health Centre",
            "Ikot Abia Cottage Hospital",
            "Oruko General Hospital",
            "Oduonim Health Post",
            "Mbokpu-Eyoakan Health Centre",
            "Oyoku Ibighi Health Centre",
            "Base Urue Offong Primary Health Centre",
            "Ikpe Oro Health Post",
            "Oruko Primary Health Centre"


        ],
        "Cross River State": [
            "Akani Esuk Health Centre",
            "Akpabuyo St Joseph Hospital",
            "Akpet Central Cottage Hospital",
            "Anantigha Primary Health Centre",
            "Anderson Primary Health Centre",
            "Aningeje Primary Health Centre",
            "Aya Medical Centre",
            "Bakor Medical centre",
            "Calabar South Family Health Centre",
            "Calabar Women and Children Hospital",
            "County Specialist Hospital",
            "Cross River University of Science and Technology (CRUTECH) Medical Centre",
            "Diamond Hill Health Centre",
            "Dr Lawrence Henshaw Memorial Hospital",
            "Eja Memorial Hospital",
            "Ekana Medical Centre",
            "Ekorinim Health Centre",
            "Ekpo Abasi Primary Health Centre",
            "Ekpri Obutong Health Centre",
            "Emmanuel Infirmiry",
            "Essierebom Primary Health Centre",
            "Faith Foundation Clinic",
            "Goldie Clinic",
            "Henshaw Town Health Post",
            "Hiltop Healthcare Foundation",
            "Holy Family Catholic Hospital",
            "Igbo-Imabana Model Primary Health Centre",
            "Ikang Primary Health Centre",
            "Ikot Edem Odo Health Centre",
            "Ikot Effiong Otop Comprehensive Health Centre (UCTH Annex)",
            "Ikot Ekpo Health Centre (Ward 10)",
            "Ikot Enebong Health Post",
            "Ishie Health Post",
            "Kasuk Health Centre",
            "Katchuan Irruan Model PHC",
            "Mambo Clinic",
            "Melrose Hospital",
            "Mma Efa Health Centre",
            "Mount Zion Medical Centre",
            "Nyahasang Health Centre",
            "Oba Comprehensive Health Centre",
            "Obanliku General Hospital",
            "Obubra General Hospital",
            "Obubra Maternal and Child Health Clinic",
            "Obudu Clinic",
            "Obudu Urban1 Primary Health Centre",
            "Ogoja Catholic Maternity Hospital",
            "Ogoja General Hospital",
            "Ogoja Santa Maria Clinic",
            "Okpoma General Hospital",
            "Okundi Comprehensive Health Centre",
            "Peace medical centre",
            "Police Hospital",
            "Sacred Heart Catholic Hospital",
            "Ugep General Hospital",
            "Ukpem General Hospital",
            "University of Calabar Medical Centre",
            "University of Calabar Teaching Hospital",
            "Wanihem Comprehensive Health Centre",
            "Yala Lutheran Hospital",
            "Calabar General Hospital",
            "Mfamosing Primary Health Center",
            "Oban Health Centre",
            "Akamkpa General Hospital"


        ]
    }
    report_keywords = [
        "radet",
        "hts",
        "prep",
        "pmtct",
        "maternal",
        "cohort",
        "report",
        "clinic",
        "pharmacy",
        "laboratory",
        "patient",
        "data",
        "biometric",
        "ahd",
        "client",
        "verification",
        "eac",
        "tb"
    ]

    expected_reports = [
        "AHD Report",
        "Biometric Data",
        "Client Verification Report",
        "Clinic Data Report",
        "EAC Report",
        "Family Index Testing Report",
        "HTS Report",
        "Laboratory Data",
        "Longitudinal PrEP Report",
        "Patient List",
        "Pharmacy Data",
        "PMTCT HTS",
        "PMTCT Maternal Cohort",
        "PrEP Cross Sectional",
        "RADET",
        "TB Longitudinal Report"
    ]

    
    facility_lga_map = {
        "Demak Clinic": "Ikot Ekpene",
        "Ikot Ebak Poly Clinic": "Eket",
        "LifeCare Clinic": "Uyo",
        "Ntan Ibiono Eduwem Clinic": "Ibiono Ibom",
        "Priscon Clinic": "Oron",
        "Ubong Abasi Specialist Clinic": "Uyo",
        "Uduak Abasi Clinic": "Abak",
        "University Teaching Hospital": "Uyo",
        "St Patricks Clinic": "Oron",
        "First Line Clinic": "Uyo",
        "Ogoja Santa Maria Clinic": "Ogoja",
        "Mambo Clinic": "Calabar South",
        "Goldie Clinic": "Calabar South"
        
    }

    
    STATE_FACILITY_MAP_V2 = {
        "Lagos State": {
            "Agege": [
                "Dunia Hospital",
                "MAYFAIR Medical Centre",
                "Mobonike Hospital",
                "Odunbaku Primary Health Centre",
                "Orile Agege General Hospital",
                "Powerline Primary Health Centre",
                "Promise Medical Centre",
                "Sango Primary Health Centre",
                "Unita Hospital"

            ],
            "Ajeromi_Ifelodun": [
                "Ajeromi General Hospital",
                "Akere Primary Health Centre",
                "All Souls Hospital",
                "Amukoko Primary Health Centre",
                "DEETAB Hospital",
                "Faleti Medical Centre",
                "Ibafon Primary Health Centre",
                "Layeni Primary Health Centre",
                "St. Milla Hospital",
                "Tolu Primary Health Centre"
            ],
            "Apapa": [
                "Ahamadiyya Muslim Hospital",
                "Apapa General Hospital",
                "Ijora Primary Health Centre",
                "Olojowon Primary Health Centre",
                "Sacred Heart Clinic"
            ],
            "Badagry": [
                "Ajara Primary Health Centre",
                "Apa Primary Health Centre",
                "Badagry General Hospital",
                "Ilado PHC",
                "Seme Primary Health Centre"
            ],
            "Ikorodu": [
                "General Hospital Ijede",
                "General Hospital Ikorodu",
                "St Raphael Divine Mercy Specialist Hospital"
            ],
            "Kosofe": [
                "Gbagada General Hospital",
                "Ketu Primary Health Centre"
            ],
            "Lagos Island": [
                "Iga Idugaran Primary Health Centre",
                "Lagos General Hospital",
                "Lagos Island Maternity Hospital",
                "Massey Street Children's Hospital",
                "Onikan General Hospital",
                "Sura Primary Health Centre"

            ],
            "Lagos Mainland": [
                "Nigerian Institute of Medical Research (NIMR)",
                "Harvey Road General Hospital",
                "Lagos State Mainland Hospital",
                "RCCG-RedeemAid Programme Action Committee CSO (Lagos)",
                "Simpson Primary Health Centre"
            ],
            "Ojo": [
                "Iba Primary Health Centre",
                "Ojo Primary Health Centre",
                "Oyem's Hospital",
                "Ijanikin Primary Health Centre",
            ],
            "Shomolu": [
                "Shomolu GH",
            ],

            "Surulere": [
                "Akerele Primary Health Centre",
                "Baruwa Primary Health Centre",
                "Coker Aguda Primary Health Centre",
                "Ejire Primary Health Centre",
                "Randle General Hospital"
            ]
        },

        "Akwa Ibom State": {
            "Abak": [
                "Afaha Obong Primary Health Centre",
                "Ebom Primary Health Center",
                "Mercy Hospital",
                "Uduak Abasi Clinic",
                "Ukpom Abak General Hospital"

            ],
            "Eastern Obolo": [
                "Iko Town Primary Health Centre"
            ],
            "Eket": [
                "Effoi Primary Health Centre",
                "Oron Eket Comprehensive Health Centre",
                "Eket Immanuel General Hospital",
                "Ikot Ebak Poly Clinic"

            ],
            "Esit Eket": [
                "Idung Assan Health Centre",
                "Ekpene Obo Cottage Hospital",
                "Uquo Primary Health Centre"

            ],
            "Essien Udim": [
                "Adiasim Health Centre",
                "Afaha Ikot Ebak Primary Health Centre",
                "Ekpenyong 1 Midim Atan Health Centre",
                "Ikot Akpan Effia Health Centre",
                "Ikot Ide Health Centre",
                "Ikpe Annang General Hospital",
                "Ikpe Annang Health Centre",
                "St. Mary's Hospital",
                "Ukana Cottage Hospital",
                "Ukana East Primary Health Centre",
                "Ukana Iba St Joseph's rehabilitation Center"

            ],
            "Etim Ekpo": [
                "Etim Ekpo General Hospital",
                "Etim Ekpo Primary Health Centre",
                "Ikot Ebo Health Centre",
                "Utu Etim Ekpo Divine Love Hospital"

            ],
            "Etinan": [
                "Etinan General Hospital",
                "Ekpene Obom QIC RH",
                "Ndon Utim Primary Health Centre",
                "Ikot Obio Inyang Primary Health Centre",
                "Etinan Primary Health Centre"

            ],
            "Ibeno": [
                "Mkpanak Primary Health Center",
                "Iwuo Achang Health Post",
                "Ibeno Cottage Hospital"
            ],
            "Ibesikpo Asutan": [
                "Nung Udoe Primary Health Centre",
                "Akpautong Mt. Camel Hospital",
                "Ikot Iko Health Centre or Nung Oku Health Centre",
                "Ikot Obio Edim Health Centre",
                "Nung Udoe Model Primary Health Centre"
            ],
            "Ibiono Ibom": [
                "Use Abat St. Theresa's Hospital",
                "Ntan Ibiono Eduwem Clinic",
                "Nsan Health Centre",
                "Ikpa Ikot Uneke Primary Health Centre",
                "Ikot Idaha Primary Health Centre",
                "Ikot Adaidem Primary Health Centre",
                "Ibiono Palmer Memorial Hospital",
                "Ibiono Handmaids Hospital"

            ],
            "Ika": [
                "Urua Inyang Primary Health Centre",
                "Nto Etuk Udo Health Centre"

            ],
            "Ikono": [
                "Ukpom-Ikono Primary Health Centre",
                "Nung Ukim Health Centre",
                "Ibiaku Primary Health Centre (BASE)",
                "Etip Ediene Primary Health Centre",
                "Ediene I Health Centre",
                "Ikono General Hospital"

            ],
            "Ikot Abasi": [
                "Base Ikot Abasi Primary Health Centre",
                "Ikot Abasi General Hospital"

            ],
            "Ikot Ekpene": [
                "Abiakpo Ikot Essien Health Centre",
                "Confidence Maternity_Health care Services",
                "Demak Clinic",
                "Ememobong Maternity",
                "Evergreen Medical Centre",
                "Ikot Ekpene General Hospital",
                "Ikot Ekpene Infectious Disease Hospital",
                "Ikot Ekpene Primary Health Centre",
                "Ikot Out Health Centre",
                "Ikot Udoe Health Centre"

            ],
            "Itu": [
                "West Itam Public Health Center",
                "Ntak Inyang Model Primary Health Center",
                "Ibom Specialist Hospital",
                "Ikot Andem Itam Primary Health Centre",
                "Mbak Atai Operational Base Primary Health Center",
                "Mary Slessor General Hospital",
                "Mbiabong Itam Health Center"

            ],
            "Mbo": [
                "Enwang Primary Health Centre",
                "Ebughu Primary Health Center",
                "Uda Health Centre",
                "Uyenghe Primary Health Centre",
                "Ibaka Primary Health Centre"
            ],
            "Mkpat Enin": [
                "Mkpat Enin Primary Health Centre",
                "Ikot Abia Cottage Hospital"

            ],
            "Nsit Atai": [
                "Nsit Atai Primary Health Centre",
                "Ikot Edebe Health Centre"

            ],
            "Nsit Ubium": [
                "Nsit Ubium Primary Health Centre",
                "Akai Ubium Cottage Hospital",
                "Ikot Ekwere Model Primary Health Centre",
                "Ikot Ekpene Udo Cottage Hospital"

            ], 
            "Nsit-Ibom": [
                "Afaha Effiong OP Base Model Primary Health Centre",
                "Mbiokporo I Model Primary Health Centre"

            ],
            "Obot Akara": [
                "Nto Edino Comprehensive Health Centre",
                "Obot Akara Primary Health Centre",
                "Nto Edino Primary Health Centre",
                "Ikot Utu Model Primary Health Centre"

            ],
            "Okobo": [
                "Okopedi Primary Health Centre",
                "Oti Oro Primary Health Centre",
                "Mbokpu Oduobo Primary Health Centre",
                "Eweme Model Primary Health Centre",
                "Ima Abasi Maternity Home, Ekeya",
                "Okobo General Hospital"

            ],
            "Onna": [
                "Onna Comprehensive Health Centre",
                "Base Abat Primary Health Centre",
                "Ikot Eko Ibon General Hospital"

            ],
            "Oron": [
                "Esin Ufot Primary Health Centre",
                "Eyo Abasi Health Post",
                "Idua Assang Health Post",
                "St Patricks Clinic",
                "Priscon Clinic",
                "Oron Christ Victory Medical Centre",
                "Uwem Foundation Specialist Hospital",
                "Oron Operational Base Primary Health Centre",
                "Oron General Hospital (Iquita)"


            ],
            "Oruk Anam": [
                "Ikot Okoro General Hospital",
                "Ekparakwa Health Centre",
                "Ikot Akpan Essien Health Centre",
                "Oruk Anam Primary Health Centre"

            ],
            "Udung Uko": [
                "Eyo Okponung Primary Health Centre",
                "Eyofin Primary Health Centre"

            ],
            "Ukanafun": [
                "Ikot Akpa Ntuk Primary Health Centre"

            ],
            "Uruan": [
                "Ekpene Ibia Primary Health Center",
                "Ibiaku Isshiet Primary Health Centre",
                "Ibiaku-Uruan Primary Health Centre",
                "Idu-Uruan Primary Health Centre",
                "Ikot Otoenyie Health Post",
                "Ituk Mbang Methodist General Hospital",
                "Mbiaya Comprehensive Health Centre",
                "Ndon Ebom Primary Health Center",
                "Nwaniba Primary Health Centre",
                "Use Primary Health Centre"

            ],
            "Urue-Offong_Oruko": [
                "Oruko General Hospital",
                "Oduonim Health Post",
                "Mbokpu-Eyoakan Health Centre",
                "Oyoku Ibighi Health Centre",
                "Base Urue Offong Primary Health Centre",
                "Ikpe Oro Health Post",
                "Oruko Primary Health Centre"

            ],
            "Uyo": [
                "Mbiabong Primary Health Centre",
                "Mbak Etoi Primary Health Centre",
                "Ikot Ayan Ikono Primary Health Centre",
                "Oku Model Health Centre Uyo",
                "Ifa Atai Health Post",
                "Ikot Okubo Primary Health Centre",
                "Idoro Obio Health Centre",
                "Uyo Police Hospital",
                "University of Uyo Medical Centre",
                "Uyo Base Primary Health Centre",
                "University Teaching Hospital",
                "Uyo St Athanasius Medical Centre",
                "Ubong Abasi Specialist Clinic",
                "LifeCare Clinic",
                "Premier Medical Centre",
                "Sheltered Specialist Hospital",
                "Our Lady of Lourdes Infirmary",
                "St. Luke's Hospital Anua",
                "Gateway Hospital",
                "First Line Clinics and Surgery"


            ],
            "Ini": [
                "Ikpe Ikot Nkon General Hospital",
                "Mbia Obong Ikot Udofia Primary Health Centre",
                "Odoro Ikpe Operational Base",
                "Usuk Ibakasi Primary Health Centre",
                "Iwerre Health Centre"

            ],
            
        },

        "Cross River State": {
            "Abi": [
                "Eja Memorial Hospital",
                "Igbo-Imabana Model Primary Health Centre"

            ],
            "Akamkpa": [
                "Aningeje Primary Health Centre",
                "Mma Efa Health Centre",
                "Mfamosing Primary Health Center",
                "Oban Health Centre",
                "Akamkpa General Hospital"

            ],
            "Akpabuyo": [
                "Akpabuyo St Joseph Hospital",
                "Ikot Edem Odo Health Centre"
            ],
            "Bakassi": [
                "Ekpri Obutong Health Centre",
                "Ikang Primary Health Centre"
            ],
            "Biase": [
                "Akpet Central Cottage Hospital",
                "Aya Medical Centre"
            ],
            "Boki": [
                "Katchuan Irruan Model PHC",
                "Okundi Comprehensive Health Centre"
            ],
            "Calabar Municipal": [
                "Bakor Medical centre",
                "Calabar Women and Children Hospital",
                "Diamond Hill Health Centre",
                "Ekorinim Health Centre",
                "Emmanuel Infirmiry",
                "Faith Foundation Clinic",
                "Hiltop Healthcare Foundation",
                "Ikot Ekpo Health Centre (Ward 10)",
                "Ikot Enebong Health Post",
                "Ishie Health Post",
                "Kasuk Health Centre",
                "Nyahasang Health Centre",
                "Police Hospital",
                "University of Calabar Medical Centre",
                "University of Calabar Teaching Hospital",
                "Calabar General Hospital"
            ],
            "Calabar South": [
                "Akani Esuk Health Centre",
                "Anantigha Primary Health Centre",
                "Anderson Primary Health Centre",
                "Calabar South Family Health Centre",
                "Cross River University of Science and Technology (CRUTECH) Medical Centre",
                "Dr Lawrence Henshaw Memorial Hospital",
                "Ekpo Abasi Primary Health Centre",
                "Essierebom Primary Health Centre",
                "Goldie Clinic",
                "Henshaw Town Health Post",
                "Mambo Clinic",
                "Mount Zion Medical Centre",
                "Peace medical centre"

            ],
            "Ikom": [
                "County Specialist Hospital",
                "Holy Family Catholic Hospital",
                "Melrose Hospital"
            ],
            "Obanliku": [
                "Obanliku General Hospital"
            ],
            "Obubra": [
                "Ekana Medical Centre",
                "Obubra General Hospital",
                "Obubra Maternal and Child Health Clinic"
            ],
            "Obudu": [
                "Obudu Clinic",
                "Obudu Urban1 Primary Health Centre",
                "Sacred Heart Catholic Hospital"
            ],
            "Odukpani": [
                "Ikot Effiong Otop Comprehensive Health Centre (UCTH Annex)",
                "Ukpem General Hospital"

            ],
            "Ogoja": [
                "Ogoja Catholic Maternity Hospital",
                "Ogoja General Hospital",
                "Ogoja Santa Maria Clinic"
            ],
            "Yakurr": [
                "Ugep General Hospital"
            ],
            "Yala": [
                "Oba Comprehensive Health Centre",
                "Okpoma General Hospital",
                "Wanihem Comprehensive Health Centre",
                "Yala Lutheran Hospital"

            ]
        }
    }

    report_name_map = {

        "AHD Report": "AHD",

        "Biometric": "Biometric Data",

        "Client Verification Report":
            "Client Verification",

        "Clinic Data Report":
            "Clinic Data",

        "EAC Report":
            "EAC",

        "Family Index Testing Report":
            "Family Index Testing",

        "HTS Report":
            "HTS",

        "Laboratory Data":
            "Laboratory Data",

        "Longitudinal PrEP Report":
            "Longitudinal PrEP",

        "Patient List":
            "Patient List",

        "Pharmacy":
            "Pharmacy Data",

        "PMTCT HTS":
            "PMTCT HTS",

        "PMTCT Maternal Cohort":
            "PMTCT Maternal Cohort",

        "PrEP Cross Sectional":
            "PrEP Cross Sectional",

        "RADET":
            "RADET",

        "TB Longitudinal Report":
            "TB Longitudinal",
    }


   

class ValidationRegistry:

    @dataclass(frozen=True, slots=True)
    class ColumnDef:
        name: str
        transform: Callable[[pd.Series], pd.Series] | None = None

    @staticmethod
    def normalize_text(series: pd.Series) -> pd.Series:
        return (
            series
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

    @staticmethod
    def to_datetime(series: pd.Series) -> pd.Series:
        return pd.to_datetime(
            series,
            errors="coerce",
        )
    
    @staticmethod
    def to_numeric(series: pd.Series) -> pd.Series:
        return pd.to_numeric(
            series,
            errors="coerce",
        )


    @classmethod
    def reason(cls, code: int) -> str:
        return cls.REASONS[code]
    

    @classmethod
    def column(cls, code: int) -> str:
        return cls.COLUMNS[code].name

    @classmethod
    def get(
        cls,
        df: pd.DataFrame,
        code: int,
    ) -> pd.Series:

        definition = cls.COLUMNS[code]

        series = df[definition.name]

        return (
            definition.transform(series)
            if definition.transform
            else series
        )

    @classmethod
    def gets(
        cls,
        df: pd.DataFrame,
        *codes: int,
    ) -> tuple[pd.Series, ...]:

        return tuple(
            cls.get(df, code)
            for code in codes
        )
    
    REASONS = MappingProxyType({
        1: "HEIs with no first DBS sample collection",
        2: "HEI-positives with no confirmatory test",
        3: "HEIs who have not received ARV prophylaxis",
        4: "Pregnant women whose gestational age is >42 weeks without a delivery date",
        5: "Pregnant positive women not linked to ART",
        6: "Positive HTS client not found in RADET",
        7: "AHD clients with no Serum CrAg test done",
        8: "Active clients with blank or unreasonably high weight values",
        9: "Active clients with no assigned case manager",
        10:"Active clients with missing care entry point",
        11: "Active clients with missing ART enrollment setting",
        12: "Active clients whose current ART regimen start date precedes the ART start date",
        13: "Active clients whose last pickup date precedes ART start date",
        14: "Active clients whose ART start date precedes date of birth",

        
    })

    COLUMNS = MappingProxyType({

    6: ColumnDef(
        "Fetal outcome (Child status)",
        transform=normalize_text,
    ),

    7: ColumnDef(
        "Date of Delivery",
        transform=to_datetime,
    ),

    8: ColumnDef(
        "Date of First DNA PCR Sample collection",
        transform=to_datetime,
    ),

    9: ColumnDef(
        "Date first DNA PCR result was received",
        transform=to_datetime,
    ),

    10: ColumnDef(
        "Result of first DNA PCR test",
        transform=normalize_text,
    ),

    11: ColumnDef(
        "Date second DNA PCR result was received",
        transform=to_datetime,
    ),

    12: ColumnDef(
        "Result of second DNA PCR test",
        transform=normalize_text,
    ),

    13: ColumnDef(
        "Date third DNA PCR result was received",
        transform=to_datetime,
    ),

    14: ColumnDef(
        "Result of third DNA PCR test",
        transform=normalize_text,
    ),

    15: ColumnDef(
        "Date of confirmatory DNA PCR test sample collection",
        transform=to_datetime,
    ),

    16: ColumnDef(
        "Date of ARV Prophylaxis Commencemment",
        transform=to_datetime,
    ),
    17: ColumnDef(
        "LMP Date",
        transform=to_datetime,
    ),

    18: ColumnDef(
        "Mother''s Current ART Status",
        transform=normalize_text,
    ),

    19: ColumnDef(
        "Patient ID",
        transform=normalize_text,
    ),

    20: ColumnDef(
        "Date Tested for HIV",
        transform=to_datetime,
    ),

    21: ColumnDef(
        "HIV Test Result",
        transform=normalize_text,
    ),
    22: ColumnDef(
        "Date Of HIV Testing (yyyy-mm-dd)",
        transform=to_datetime,
    ),

    23: ColumnDef(
        "Final HIV Test Result",
        transform=normalize_text,
    ),

    24: ColumnDef(
        "ART Start Date (yyyy-mm-dd)",
        transform=to_datetime,
    ),

    25: ColumnDef(
        "Age",
        transform=to_numeric,
    ),

    26: ColumnDef(
        "Last CD4 Count",
    ),

    27: ColumnDef(
        "Care Entry Point",
        transform=normalize_text,
    ),

    28: ColumnDef(
        "Current ART Status",
        transform=normalize_text,
    ),

    29: ColumnDef(
        "Client Verification Outcome",
        transform=normalize_text,
    ),

    30: ColumnDef(
        "Patient Identifier",
        transform=normalize_text,
    ),

    31: ColumnDef(
        "Serum crAg",
        transform=normalize_text,
    ),
    32: ColumnDef(
        "Current Weight (kg)",
        transform=to_numeric,
    ),

    33: ColumnDef(
        "Last Pickup Date (yyyy-mm-dd)",
        transform=to_datetime,
    ),

    34: ColumnDef(
        "Case Manager",
        transform=normalize_text,
    ),
    35: ColumnDef(
        "ART Enrollment Setting",
        transform=normalize_text,
    ),
    36: ColumnDef(
        "Date of Start of Current ART Regimen",
        transform=to_datetime,
    ),

    
})