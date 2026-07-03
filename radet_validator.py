
from openpyxl import load_workbook
import sqlite3
import os
import numpy as np
from datetime import datetime, timedelta
import pandas as pd
import app_cache
from parameter import ColumnConfig, ValidationRegistry
from validator import ReportUtils, WormHole, ValidationResult
import logging
logger = logging.getLogger("uvicorn")
from datetime import datetime
today = datetime.today().date() 
now = pd.Timestamp.now()


def validate_radet_dates_flexible(df: pd.DataFrame, filename: str, file):

    return ReportUtils.run_validation(
        df,
        filename,
        file,
        post_validator=_validateReport_rules,
    )



def _validateReport_rules(
    df,
    filename,
    result: ValidationResult,
):
    
    df.columns = df.columns.str.replace(r"\s+", " ", regex=True).str.strip()
    date_formats = ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y")
    df = df.copy()

    key = app_cache.get_cache_key(filename)
    ahd_df = app_cache.DA.get(key)
    reason = ValidationRegistry.reason(7)

    if WormHole.has(
        df,
        19,
        24,
        25,
        26,
        27,
        28,
        29,
    ):

        working = df.copy()
        working["original_index"] = working.index

        (
            patient_id,
            art_start_date,
            age,
            cd4,
            care_entry,
            art_status,
            client_verification,
        ) = WormHole.fetch(
            working,
            19,
            24,
            25,
            26,
            27,
            28,
            29,
        )

        patient_key = ValidationRegistry.get(19)

        cd4_raw = (
            cd4.fillna("")
            .astype(str)
            .str.strip()
            .str.replace(
                " ",
                "",
                regex=False,
            )
        )

        cd4_numeric = pd.to_numeric(
            cd4_raw.str.extract(
                r"(\d+\.?\d*)"
            )[0],
            errors="coerce",
        )

        cond_cd4 = (
            (cd4_numeric < 200)
            | cd4_raw.str.startswith("<")
        )

        rade_t_mask = (
            (art_start_date >= pd.Timestamp("2025-10-01"))
            & ~care_entry.eq("transfer-in")
            & (age >= 10)
            & cond_cd4
            & art_status.isin(
                [
                    "active",
                    "active restart",
                ]
            )
            & client_verification.isin(
                [
                    "",
                    "valid",
                ]
            )
        )

        filtered = working.loc[rade_t_mask].copy()
        filtered[patient_key] = patient_id.loc[rade_t_mask].values

        ahd = ahd_df.copy()

        ahd.columns = (
            ahd.columns
            .str.replace(
                r"\s+",
                " ",
                regex=True,
            )
            .str.strip()
        )

        if "Patient Identifier" in ahd.columns:
            ahd = ahd.rename(
                columns={
                    "Patient Identifier": patient_key,
                }
            )

        if WormHole.has(
            ahd,
            19,
            31,
        ):

            (
                ahd_patient,
                serum_crag,
            ) = WormHole.fetch(
                ahd,
                19,
                31,
            )

            lookup = pd.DataFrame(
                {
                    patient_key: ahd_patient,
                    "Serum crAg": serum_crag.replace(
                        [
                            "",
                            "nan",
                            "none",
                        ],
                        pd.NA,
                    ),
                }
            )

            merged = filtered.merge(
                lookup,
                on=patient_key,
                how="inner",
            )

            invalid_rows = (
                merged.loc[
                    merged["Serum crAg"].isna(),
                    "original_index",
                ]
                .tolist()
            )

            result.warn(
                filename=filename,
                rows=invalid_rows,
                reason=reason,
            )

        else:

            missing = [
                ValidationRegistry.column(code)
                for code in (
                    19,
                    31,
                )
                if not WormHole.has(ahd, code)
            ]

            result.errors.append(
                {
                    "file": filename,
                    "error": (
                        "AHD dataset missing columns: "
                        f"{', '.join(missing)}"
                    ),
                }
            )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                19,
                24,
                25,
                26,
                27,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    key = app_cache.get_cache_key(filename)
    app_cache.DR[key] = df.copy()
    reason = ValidationRegistry.reason(8)
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    
    if WormHole.has(
        df,
        32,
        33,
        28,
        29,
        ):


        x = now.to_period("Q").start_time
        y = now.to_period("Q").end_time

        (
            weight,
            last_pickup,
            art_status,
            verification_outcome,
        ) = WormHole.fetch(
            df,
            32,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        weight = pd.to_numeric(
            weight,
            errors="coerce",
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        verification_outcome = (
            verification_outcome
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        recent_pickup = (
            (last_pickup >= x)
            & (last_pickup <= y)
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            verification_outcome.eq("")
            | verification_outcome.eq("valid")
        )

        # --- Combined weight rule ---
        weight_issue = (
            weight.isna()
            | (weight > 200)
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & recent_pickup
            & weight_issue
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                32,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        34,  
        33, 
        28,  
        29, 
    ):
        reason = ValidationRegistry.reason(8)

        (
            case_manager,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            34,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        case_manager = (
            case_manager
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # --- Conditions ---
        date_valid = last_pickup.notna()

        case_manager_blank = case_manager.eq("")

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        # --- Final mask ---
        invalid_mask = (
            date_valid
            & case_manager_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[invalid_mask].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                34,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        27,
        24,
        28,
        29,
        ):
        reason = ValidationRegistry.reason(10)

        cutoff_date = pd.Timestamp("2023-09-30")

        (
            care_entry,
            art_start,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            27,
            24,
            28,
            29,
        )

        art_start = pd.to_datetime(
            art_start,
            errors="coerce",
        )

        care_entry = (
            care_entry
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = art_start.notna()

        recent_start = (
            art_start > cutoff_date
        )

        care_entry_blank = (
            care_entry.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & recent_start
            & care_entry_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                27,
                24,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    if WormHole.has(
        df,
        35,  
        33,  
        28, 
        29,  
    ):
        reason = ValidationRegistry.reason(11)

        (
            enrollment,
            last_pickup,
            art_status,
            client_ver,
        ) = WormHole.fetch(
            df,
            35,
            33,
            28,
            29,
        )

        last_pickup = pd.to_datetime(
            last_pickup,
            errors="coerce",
        )

        enrollment = (
            enrollment
            .fillna("")
            .astype(str)
            .str.strip()
        )

        art_status = (
            art_status
            .fillna("")
            .astype(str)
            .str.strip()
        )

        client_ver = (
            client_ver
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        date_valid = last_pickup.notna()

        enrollment_blank = (
            enrollment.eq("")
        )

        art_valid = art_status.isin(
            [
                "Active",
                "Active Restart",
            ]
        )

        client_valid = (
            client_ver.eq("")
            | client_ver.eq("valid")
        )

        invalid_mask = (
            date_valid
            & enrollment_blank
            & art_valid
            & client_valid
        )

        invalid_rows = df.index[
            invalid_mask
        ].tolist()

        

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (
                35,
                33,
                28,
                29,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    "Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    