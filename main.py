import io
import os
import re
import sys
import pytz
import json
import socket
import signal
import uvicorn
import logging
import requests
import numpy as np
import pandas as pd
from fastapi import Query
from typing import List, Dict
from fastapi import APIRouter
from datetime import datetime
from pydantic import BaseModel
from dotenv import load_dotenv
from urllib.parse import unquote
from fastapi import HTTPException
from parameter import ColumnConfig
from openpyxl import load_workbook
import threading, time, webbrowser
logger = logging.getLogger("uvicorn")
from validate_hts import validate_hts
from validate_PrEP import validate_PrEP
from fastapi.staticfiles import StaticFiles
from openpyxl.utils import get_column_letter
from validator import ReportUtils, ReportValidator
from datetime import datetime, timedelta, timezone
from fastapi.middleware.cors import CORSMiddleware
from validate_EAC_Report import validate_EAC_Report
from validate_AHD_Report import validate_AHD_Report
from msal_lib import mountSpaceX, spinSpaceX, spaceX
from validate_PMTCT_HTS import validate_PMTCT_HTS_Report
from radet_validator import validate_radet_dates_flexible
from validate_Pharmacy_Data import validate_Pharmacy_Data
from validate_Biometric_Data import validate_Biometric_Data
from validate_Laboratory_Data import validate_Laboratory_Data
from validate_Clinic_Data_Report import validate_Clinic_Data_Report
from validate_client_verification import validate_Client_verification
from fastapi import FastAPI, UploadFile, File,  HTTPException, Request
from validate_Patient_Linelist import validate_Patient_Linelist_Report
from validate_PMTCT_Maternal_Cohort import validate_PMTCT_Maternal_Cohort
from validate_TB_Longitudinal_Report import validate_TB_Longitudinal_Report
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from validate_Longitudinal_PrEP_Report import validate_Longitudinal_PrEP_Report
from validate_Family_Index_Testing_Report import validate_Family_Index_Testing_Report
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
DATA_DIR = os.path.join(DESKTOP, "Report-merger")
os.makedirs(DATA_DIR, exist_ok=True)
TZONE = timezone(timedelta(hours=1))
from io import BytesIO
router = APIRouter()
load_dotenv()
LINELIST_STORE = {}
buffer = BytesIO()
app = FastAPI()

CLIENT_ID = "1d0ff4e3-f01c-476d-8277-9efd8a6c9fdb"
CLIENT_SECRET = "iRc8Q~1j6G2uArd-gebUwQwZLdEiu2XiQXrjuaf1"
TENANT_ID = "99e2138a-db4f-43f7-8783-73dc730aec28"
DRIVE_ID = "b!AXvBSXXnJEq1KPEUgbFHXTp3DOtwn0ZHlpxO47wBC7z7bbOBFg0cQ53ZtyEixoAR"
BASE_FOLDER_PATH = "Documents/ECEWS ACE5"
BASE_FOLDER_PATH_FLAG = "ECEWS ACE-5/Target_f"
FRONTEND_URL="http://localhost:3000,http://127.0.0.1:3000"
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["https://graph.microsoft.com/.default"]
GRAPH_BASE_URL="https://graph.microsoft.com/v1.0"
LIST_CHILDREN_TEMPLATE="/drives/{DRIVE_ID}/root:/{path}:/children"
UPLOAD_TEMPLATE="/drives/{DRIVE_ID}/root:/{folder_path}/{filename}:/content"
DELETE_TEMPLATE="/drives/{DRIVE_ID}/root:/{path}/{filename}"


REPORT_VALIDATORS = {
    "HTS Report": validate_hts,
    "AHD Report": validate_AHD_Report,
    "Client Verification Report": validate_Client_verification,
    "Clinic Data Report": validate_Clinic_Data_Report,
    "EAC Report": validate_EAC_Report,
    "Family Index Testing Report": validate_Family_Index_Testing_Report,
    "Laboratory Data": validate_Laboratory_Data,
    "Longitudinal PrEP Report": validate_Longitudinal_PrEP_Report,
    "Pharmacy Data": validate_Pharmacy_Data,
    "PMTCT HTS": validate_PMTCT_HTS_Report,
    "PMTCT Maternal Cohort": validate_PMTCT_Maternal_Cohort,
    "PrEP Cross Sectional": validate_PrEP,
    "TB Longitudinal Report": validate_TB_Longitudinal_Report,
    "Patient List": validate_Patient_Linelist_Report,
    "Biometric Data": validate_Biometric_Data,
    "RADET": validate_radet_dates_flexible,

}


@app.get("/states-full")
def get_states_full():
    return ColumnConfig.STATE_FACILITY_MAP_V2


frontend_urls = os.getenv("FRONTEND_URL", "")
allow_origins = [url.strip() for url in frontend_urls.split(",") if url]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/download_linelist/{filename}")
def download_linelist(filename: str):

    data = LINELIST_STORE.get(filename)

    if not data:
        return JSONResponse(
            status_code=404,
            content={"error": "Linelist not found"}
        )

    df = pd.DataFrame(data)
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    facility_name = (
        df["Facility Name"].iloc[0]
        if "Facility Name" in df.columns
        else "Unknown"
    )

    safe_facility = re.sub(r"[^\w\s-]", "", facility_name).strip()
    safe_facility = safe_facility.replace(" ", "_")

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl",
        date_format="yyyy-mm-dd",
        datetime_format="yyyy-mm-dd"
    ) as writer:

        df.to_excel(writer, index=False, sheet_name="Linelist")
        worksheet = writer.sheets["Linelist"]
        for idx, col in enumerate(df.columns, 1):
            if "date" in col.lower():
                for row in range(2, len(df) + 2):
                    cell = worksheet.cell(row=row, column=idx)
                    cell.number_format = "yyyy-mm-dd"

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_facility}_Linelist.xlsx"'
        }
    )


@app.post("/login")
async def login(request: Request):
    data = await request.json()
    user = data.get("user")
    password = data.get("password")

    if user == "admin" and password == "#sb12dd":
        return {"success": True}

    raise HTTPException(
        status_code=401,
        detail="Invalid username or password"
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}


def convert_size(size):

    if size is None:
        return "0 B"

    try:
        size = float(size)
    except:
        return "0 B"

    kb = size / 1024
    mb = kb / 1024
    gb = mb / 1024

    if gb >= 1:
        return f"{gb:.2f} GB"
    elif mb >= 1:
        return f"{mb:.2f} MB"
    elif kb >= 1:
        return f"{kb:.2f} KB"
    else:
        return f"{int(size)} B"


def format_datetime(iso_string):
    if not iso_string:
        return ""
    dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
    dt = dt + timedelta(hours=1)
    formatted = dt.strftime("%d/%m/%Y %I:%M %p")
    return formatted.replace(" 0", " ")



@app.get("/reports/types")
def get_report_types():
    return [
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
        "TB Longitudinal Report",
    ]


def pairFiles(
    states: list[str],
    reports: list[str],
    facilities: list[str] = None
):

    all_dfs = []

    for state in states:
        for report in reports:
            path = f"{BASE_FOLDER_PATH}/{state}/LAMISPlus Daily Deliverable/{report}"
            files = spinSpaceX(path, state)

            if not files:
                continue
            temp_df = pd.DataFrame(files)
            if temp_df.empty:
                continue

            temp_df["State"] = state
            temp_df["Report Type"] = report

            all_dfs.append(temp_df)

    if not all_dfs:
        return None
    df = pd.concat(all_dfs, ignore_index=True)


    if "created_time" in df.columns:
        df["created_time"] = pd.to_datetime(df["created_time"], errors="coerce")
        today = pd.Timestamp(datetime.now().date())
        df = df[df["created_time"].dt.date == today.date()]

    if "size" in df.columns:
        df["size"] = pd.to_numeric(
            df["size"],
            errors="coerce"
        ).fillna(0)

        df["size"] = df["size"].apply(convert_size)

    df = df.rename(columns={
        "name": "Facility Name",
        "size": "File Size",
        "created_time": "Created Time"
    })


    if "Facility Name" in df.columns:
        df["Facility Name"] = (
            df["Facility Name"]
            .astype(str)
            .apply(ReportUtils.normalize_facility_name)
        )

    if "LGA" not in df.columns:
        df["LGA"] = "Unknown"


    df["LGA"] = (
        df["Facility Name"]
        .map(ColumnConfig.facility_lga_map)
        .fillna(df["LGA"])
    )

    if facilities:
        facilities = set(facilities)

        df["facility_key"] = (
            df["State"].astype(str)
            + "||"
            + df["LGA"].astype(str)
            + "||"
            + df["Facility Name"].astype(str)
        )

        df = df[df["facility_key"].isin(facilities)]
        df.drop(columns=["facility_key"], inplace=True)

    if df.empty:
        return None


    EXPECTED_TOTAL = len(ColumnConfig.expected_reports)
    report_counts = (
        df.groupby("Facility Name")["Report Type"]
        .nunique()
    )

    df["Reports Uploaded"] = (
        df["Facility Name"]
        .map(report_counts)
    )

    df["Reports Missing"] = (
        EXPECTED_TOTAL - df["Reports Uploaded"]
    ).clip(lower=0)
    facility_missing_map = {}

    for facility, group in df.groupby("Facility Name"):

        uploaded = set(
            group["Report Type"].unique()
        )

        missing = [
            r for r in ColumnConfig.expected_reports
            if r not in uploaded
        ]

        facility_missing_map[facility] = missing

    df["Missing Report Names"] = (
        df["Facility Name"]
        .map(
            lambda x: ", ".join(
                facility_missing_map.get(x, [])
            )
        )
    )

    df["flag_Reason"] = ""
    df["version_control"] = "v1.0.2"
    final_columns = [
        "State",
        "LGA",
        "Facility Name",
        "version_control",
        "Report Type",
        "Reports Uploaded",
        "Reports Missing",
        "Missing Report Names",
        "File Size",
        "Created Time",
        "flag_Reason"
    ]

    # keep only existing columns
    final_columns = [
        c for c in final_columns
        if c in df.columns
    ]

    df = df[final_columns]
    df = df.drop_duplicates()
    df = df.sort_values(
        by=[
            "State",
            "LGA",
            "Facility Name",
            "Report Type"
        ]
    )

    file_path = os.path.join(
        DATA_DIR,
        "MERGED_REPORT.csv"
    )

    df.to_csv(
        file_path,
        index=False,
        encoding="utf-8"
    )

    return file_path


class MergeRequest(BaseModel):
    states: list[str]
    reports: list[str]
    facilities: list[str] = []


@app.post("/reports/merge-download")
def merge_download(data: MergeRequest):

    file_path = pairFiles(
        states=data.states,
        reports=data.reports,
        facilities=data.facilities
    )

    if not file_path:
        return {"error": "No data found"}

    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=os.path.basename(file_path)
    )



_cached_time = None
_last_fetch = None

def get_real_time():
    global _cached_time, _last_fetch

    now = datetime.now(timezone.utc)

    if not _last_fetch or (now - _last_fetch) > timedelta(seconds=60):
        try:
            res = requests.get(
                "http://worldtimeapi.org/api/timezone/Africa/Lagos",
                timeout=3
            )
            data = res.json()


            api_time = datetime.fromisoformat(data["datetime"])
            _cached_time = api_time.astimezone(timezone.utc)
            _last_fetch = now

        except Exception:
            if _cached_time:
                return _cached_time
            return now

    return _cached_time



@app.get("/upload-status")
def upload_status():
    lagos_time = get_real_time().astimezone(TZONE)

    weekday = lagos_time.weekday()  
    hour = lagos_time.hour


    if 0 <= weekday <= 4:  
        open_hour = 14   
        close_hour = 17 
    else:
        open_hour = None
        close_hour = None


    is_open = (
        open_hour is not None and
        open_hour <= hour < close_hour
    )

    next_open = None
    next_close = None

    if is_open:
        next_close = lagos_time.replace(
            hour=close_hour,
            minute=0,
            second=0,
            microsecond=0
        )
    else:
        if open_hour is not None and hour < open_hour:
            next_open = lagos_time.replace(
                hour=open_hour,
                minute=0,
                second=0,
                microsecond=0
            )
            next_close = next_open.replace(hour=close_hour)
        else:
            for i in range(1, 8):
                next_day = (weekday + i) % 7
                if 0 <= next_day <= 4:  
                    next_open_hour = 14
                    next_close_hour = 17
                    break
            else:
                return {
                    "is_open": False,
                    "next_open_time": None,
                    "next_close_time": None
                }

            next_open = (lagos_time + timedelta(days=i)).replace(
                hour=next_open_hour,
                minute=0,
                second=0,
                microsecond=0
            )
            next_close = next_open.replace(hour=next_close_hour)

    return {
        "is_open": is_open,
        "next_open_time": next_open.isoformat() if next_open else None,
        "next_close_time": next_close.isoformat() if next_close else None
    }



@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    results = []
    dx = []
    errors = []
    warnings = []

    onedrive_states = mountSpaceX(BASE_FOLDER_PATH)
    for file in files:
        current_flagged_rows = []
        content = await file.read()   
        normalized_name = ReportUtils.normalize_filename_by_facility(file.filename)
        try:

            df = ReportUtils.extract_file_from_bytes(content, file.filename)
            df = ReportUtils.normalize_state_column(df)
            df = ReportValidator.normalize_lga_column(df)
            df.columns = df.columns.str.strip()
            report_type, detection_info = ReportUtils.detect_report_type(df)

            if not ReportUtils.validate_filename_against_facility_map(file.filename):
                errors.append({
                    "file": file.filename,
                    "error": "File name does not match any facility in mapping. Upload rejected."
                })
                continue

            if report_type is None:
                if detection_info.get("extra_columns"):
                    errors.append({
                        "file": file.filename,
                        "error": f"New column detected: {', '.join(detection_info['extra_columns'])}",
                        "likely_report": detection_info.get("likely_report"),
                        "missing_columns": detection_info.get("missing_columns", []),
                        "extra_columns": detection_info.get("extra_columns", [])
                    })
                else:
                    errors.append({
                        "file": file.filename,
                        "error": "Report type could not be determined",
                        "likely_report": detection_info.get("likely_report"),
                        "missing_columns": detection_info.get("missing_columns", []),
                        "extra_columns": []
                    })

                continue

            validator = REPORT_VALIDATORS.get(report_type)
            if validator:
                df, validation_errors, flagged_rows, report_warnings = validator(
                    df,
                    file.filename,
                    file,
                )

                current_flagged_rows = flagged_rows
                warnings.extend(report_warnings)
                errors.extend(validation_errors)

                LINELIST_STORE[file.filename] = ReportUtils.build_linelist(df, flagged_rows)

                if validation_errors:
                    continue
          
            if report_type in ColumnConfig.REPORTS_WITHOUT_STATE:
                facility_col = "Facility Name" if "Facility Name" in df.columns else "Facility"

                if facility_col not in df.columns:
                    errors.append({
                        "file": file.filename,
                        "error": "Facility column not found for state mapping"
                    })
                    continue

                facility_value = str(df[facility_col].dropna().iloc[0]).strip()
                matched_states = [
                    state for state, facilities in ColumnConfig.STATE_FACILITY_MAP.items()
                    if facility_value in facilities
                ]

                if len(matched_states) == 1:
                    df["State"] = matched_states[0]

                elif len(matched_states) > 1:
                    errors.append({
                        "file": file.filename,
                        "error": f"Facility '{facility_value}' exists in multiple states",
                        "possible_states": matched_states
                    })
                    continue

                else:
                    errors.append({
                        "file": file.filename,
                        "error": f"Facility '{facility_value}' not found in mapping"
                    })
                    continue

            first_row = df.iloc[0]
            state = str(first_row.get("State")).strip()

            facility_col = "Facility Name" if "Facility Name" in df.columns else "Facility"
            facilities_in_file = df[facility_col].dropna().unique()
            target_folder = f"{BASE_FOLDER_PATH}/{state}/LAMISPlus Daily Deliverable/{report_type}"

            facility_name = ReportUtils.normalize_filename_by_facility(
                file.filename,
         
            )

            clean_report_name = ColumnConfig.report_name_map.get(
                report_type,
                report_type
            )

            standardized_filename = (
                f"{facility_name} {clean_report_name}.xlsx"
            )

            res = await spaceX(
                content,
                standardized_filename,
                target_folder
            )

            if res.get("status") == "error":
                errors.append({
                    "file": file.filename,
                    "error": res.get("error", "Upload failed")
                })
                continue

            if current_flagged_rows:

                flagged_indices = [
                    row["index"]
                    for row in current_flagged_rows
                ]

                flagged_df = df.iloc[flagged_indices].copy()

                reason_map = {
                    row["index"]: row["reason"]
                    for row in current_flagged_rows
                }

                flagged_df["Reason"] = flagged_df.index.map(reason_map)

                with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                    flagged_df.to_excel(writer, index=False, sheet_name="Flagged Rows")

                    workbook = writer.book
                    worksheet = writer.sheets["Flagged Rows"]

                    date_format = "YYYY-MM-DD"
                    for col_idx, col in enumerate(flagged_df.columns, 1):
                        if pd.api.types.is_datetime64_any_dtype(flagged_df[col]):
                            fmt = "YYYY-MM-DD"
                        elif col == "Current Viral Load (c/ml)":
                            fmt = "0"
                        else:
                            continue

                        for row in range(2, len(flagged_df) + 2):
                            worksheet.cell(row=row, column=col_idx).number_format = fmt
 
                buffer.seek(0)

                flag_folder = (
                    f"{BASE_FOLDER_PATH_FLAG}/{state}/{report_type}"
                )

                flag_filename = (
                    f"{facility_name} {clean_report_name} Flags.xlsx"
                )

                await spaceX(
                    buffer.getvalue(),
                    flag_filename,
                    flag_folder
                )

            results.append({
                "filename": file.filename,
                "status": "uploaded"
            })

            dx.append(f"{state} → {report_type}")

        except Exception as e:
            errors.append({"file": file.filename, "error": str(e)})

    seen = set()
    unique_warnings = []

    for w in warnings:
        key = (w["file"], w["warning"], tuple(w.get("rows", [])))

        if key not in seen:
            seen.add(key)
            unique_warnings.append(w)

    warnings = unique_warnings
    response_data = {
        "matched_info": dx,
        "uploaded": results,
        "errors": errors,
        "warnings": warnings
    }

    return response_data



if __name__ == "__main__":
    import threading, time, webbrowser
    import uvicorn

    def open_browser():
        time.sleep(1)
        webbrowser.open("http://127.0.0.1:8000")

    threading.Thread(target=open_browser, daemon=True).start()

    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)