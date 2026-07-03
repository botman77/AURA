import re
import io
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Iterable
from openpyxl import load_workbook
from types import MappingProxyType
from dataclasses import dataclass, field
from parameter import ColumnConfig, ValidationRegistry



class ReportValidator:

    _validators = {}
    _LGA_COLUMNS = ("L.G.A", "LGA")
    _STATE_COLUMNS = ("State", "STATE")
    _EXTENSION_PATTERN = re.compile(r"\.xlsx?$", re.IGNORECASE)
    _DATE_PATTERN_1 = re.compile(r"\d{4}[-_]\d{2}[-_]\d{2}")
    _DATE_PATTERN_2 = re.compile(r"\d{8}")
    _COPY_PATTERN = re.compile(r"\(\d+\)|\bcopy\b", re.IGNORECASE)
    _PUNCTUATION_PATTERN = re.compile(r"[^\w\s\-/]")
    _WHITESPACE_PATTERN = re.compile(r"\s+") 
    _STATE_SUFFIX_PATTERN = re.compile(r"\s*state$", re.IGNORECASE)

    LGA_REPLACEMENTS = {
        "Urue-Offong/Oruko": "Urue-Offong-Oruko",
        "Confidence Maternity/Health care Services": "Confidence Maternity_Health care Services",
        "Ajeromi/Ifelodun": "Ajeromi-Ifelodun",
    }



    @classmethod
    def register(cls, report_name, validator):
        cls._validators[report_name] = validator

    @classmethod
    def get(cls, report_name):
        return cls._validators.get(report_name)
    

    @classmethod
    def normalize_lga_column(cls, df: pd.DataFrame) -> pd.DataFrame:
        lga_col = next(
            (column for column in cls._LGA_COLUMNS if column in df.columns),
            None,
        )

        if lga_col is None:
            return df

        df[lga_col] = (
            df[lga_col]
            .astype(str)
            .str.strip()
            .replace(cls.LGA_REPLACEMENTS)
        )

        return df
    

class WormHole:

    @staticmethod
    def fetch(df, *codes):
        return ValidationRegistry.gets(df, *codes)

    @staticmethod
    def has(df, *codes):
        return all(
            ValidationRegistry.column(code)
            in df.columns
            for code in codes
        )

    @staticmethod
    def locate(df, mask):
        return df.index[mask].tolist()

    

class ExcelReader:

    ALLOWED_EXTENSIONS = frozenset({".xlsx"})

    @classmethod
    def validate_extension(cls, filename: str) -> None:
        suffix = Path(filename).suffix.lower()

        if suffix not in cls.ALLOWED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type '{suffix}'. "
                f"Supported extensions: {', '.join(cls.ALLOWED_EXTENSIONS)}"
            )

    @staticmethod
    def read(content: bytes, **kwargs) -> pd.DataFrame:
        return pd.read_excel(
            io.BytesIO(content),
            **kwargs,
        )

    @classmethod
    def read_file(cls, content: bytes, filename: str, **kwargs) -> pd.DataFrame:
        cls.validate_extension(filename)

        try:
            return cls.read(content, **kwargs)
        except Exception as exc:
            raise ValueError(
                "Invalid or corrupted Excel file."
            ) from exc


class ReportUtils:

    FACILITY_REPLACEMENTS = {
            "Nwaniba Primary Health Centre":
                "Nwaniba-Primary Health Centre",
        }
    
    _PUNCTUATION_PATTERN = re.compile(r"[^\w\s\-/]")
    _WHITESPACE_PATTERN = re.compile(r"\s+")
    _COLUMN_SPACE_PATTERN = re.compile(r"\s+")

    @staticmethod
    def extract_file_from_bytes(content: bytes, filename: str) -> pd.DataFrame:
        ExcelReader.validate_extension(filename)

        try:
            return ExcelReader.read(content)
        except Exception as exc:
            raise ValueError("Invalid or corrupted Excel file") from exc
        
    
    @staticmethod
    def normalize_filename(filename: str) -> str:
        name = filename.lower()

        name = ReportValidator._EXTENSION_PATTERN.sub("", name)
        name = ReportValidator._DATE_PATTERN_1.sub("", name)
        name = ReportValidator._DATE_PATTERN_2.sub("", name)
        name = ReportValidator._COPY_PATTERN.sub("", name)
        name = ReportValidator._PUNCTUATION_PATTERN.sub(" ", name)
        name = ReportValidator._WHITESPACE_PATTERN.sub(" ", name)

        return name.strip()
    
    
    @staticmethod
    def normalize_state_column(df: pd.DataFrame) -> pd.DataFrame:
        state_col = next(
            (column for column in ReportValidator._STATE_COLUMNS if column in df.columns),
            None,
        )

        if state_col is None:
            return df

        df[state_col] = (
            df[state_col]
            .astype(str)
            .str.strip()
            .str.replace(
                ReportValidator._STATE_SUFFIX_PATTERN,
                "",
                regex=True,
            )
            .str.strip()
            .add(" State")
        )

        return df
    
    

    @staticmethod
    def _build_reason_map(flagged_rows: list) -> dict:
        reason_map = {}

        for row in flagged_rows:
            reason_map.setdefault(
                row["index"],
                []
            ).append(row["reason"])

        return reason_map

    @staticmethod
    def _convert_datetime_columns(df: pd.DataFrame) -> pd.DataFrame:
        datetime_cols = df.select_dtypes(
            include=["datetime64", "datetimetz"]
        ).columns

        for col in datetime_cols:
            df[col] = df[col].astype(str)

        return df

    @staticmethod
    def build_linelist(
        df: pd.DataFrame,
        flagged_rows: list
    ) -> list:

        if not flagged_rows:
            return []

        indices = sorted(
            {row["index"] for row in flagged_rows}
        )

        linelist_df = df.loc[indices].copy()

        reason_map = ReportUtils._build_reason_map(
            flagged_rows
        )

        linelist_df["flag_reason"] = (
            linelist_df.index.map(
                lambda idx: ", ".join(
                    reason_map.get(idx, [])
                )
            )
        )

        linelist_df = (
            linelist_df
            .replace([np.inf, -np.inf], np.nan)
            .fillna("")
        )

        linelist_df = ReportUtils._convert_datetime_columns(
            linelist_df
        )

        return linelist_df.to_dict(
            orient="records"
        )

    REPORT_CONFIGS  = {
        "AHD Report": ColumnConfig.AHD_COLUMNS,
        "Biometric Data": ColumnConfig.BIOMETRIC_COLUMNS,
        "Client Verification Report": ColumnConfig.CLIENT_VERIFICATION_COLUMNS,
        "Clinic Data Report": ColumnConfig.CLINIC_DATA_COLUMNS,
        "EAC Report": ColumnConfig.EAC_COLUMNS,
        "Family Index Testing Report": ColumnConfig.FAMILY_INDEX_TESTING_COLUMNS,
        "HTS Report": ColumnConfig.HTS_COLUMNS,
        "Laboratory Data": ColumnConfig.LABORATORY_COLUMNS,
        "Longitudinal PrEP Report": ColumnConfig.LONGITUDINAL_PREP_COLUMNS,
        "Patient List": ColumnConfig.PATIENT_LINELIST_COLUMNS,
        "Pharmacy Data": ColumnConfig.PHARMACY_COLUMNS,
        "PMTCT HTS": ColumnConfig.PMTCT_HTS_COLUMNS,
        "PMTCT Maternal Cohort": ColumnConfig.PMTCT_MATERNAL_COHORT_COLUMNS,
        "PrEP Cross Sectional": ColumnConfig.PREP_COLUMNS,
        "RADET": ColumnConfig.RADET_COLUMNS,
        "TB Longitudinal Report": ColumnConfig.TB_LONGITUDINAL,
    }



    @staticmethod
    def instance_period(
        reference: pd.Timestamp | None = None,
    ) -> tuple[pd.Timestamp, pd.Timestamp]:

        now = reference or pd.Timestamp.today()

        return (
            (
                pd.Timestamp(now.year, 10, 1),
                pd.Timestamp(now.year + 1, 9, 30),
            )
            if now.month >= 10
            else (
                pd.Timestamp(now.year - 1, 10, 1),
                pd.Timestamp(now.year, 9, 30),
            )
        )

    @classmethod
    def _find_best_match(cls, df):
        scores = {}

        for report, columns in cls.REPORT_CONFIGS.items():
            missing, extra = cls.detect_columns(df, columns)

            scores[report] = {
                "missing": missing,
                "extra": extra,
            }

            if not missing and not extra:
                return report, {}

        best = min(
            scores,
            key=lambda r: len(scores[r]["missing"]) + len(scores[r]["extra"])
        )

        return None, {
            "likely_report": best,
            "missing_columns": scores[best]["missing"],
            "extra_columns": scores[best]["extra"],
        }
    

    @classmethod
    def detect_report_type(cls, df: pd.DataFrame):
        df.columns = df.columns.str.strip()
        return cls._find_best_match(df)
    


    ALL_FACILITIES = {
        facility.lower().strip()
        for facilities in ColumnConfig.STATE_FACILITY_MAP.values()
        for facility in facilities
    }

    @classmethod
    def validate_filename_against_facility_map(cls, filename: str) -> bool:
        filename = filename.lower()

        return any(
            facility in filename
            for facility in cls.ALL_FACILITIES
        )
    

    @staticmethod
    def detect_columns(
        df: pd.DataFrame,
        expected_columns: Iterable[str],
    ) -> tuple[list[str], list[str]]:

        expected = set(expected_columns)
        actual = set(df.columns)

        missing = sorted(expected - actual)
        extra = sorted(actual - expected)

        return missing, extra



    @classmethod
    def normalize_filename_by_facility(cls, filename: str) -> str:

        match_name = cls.normalize_filename(filename)

        for facilities in ColumnConfig.STATE_FACILITY_MAP.values():

            for facility in sorted(
                facilities,
                key=len,
                reverse=True,
            ):

                normalized_facility = cls._normalize_facility_name(
                    facility
                )

                pattern = rf"\b{re.escape(normalized_facility)}\b"

                if re.search(pattern, match_name):
                    return cls.FACILITY_REPLACEMENTS.get(
                        facility,
                        facility,
                    )

        return "Unknown Facility"
    

    @classmethod
    def _normalize_facility_name(cls, facility: str) -> str:
        return cls._WHITESPACE_PATTERN.sub(
            " ",
            cls._PUNCTUATION_PATTERN.sub(
                " ",
                facility.lower().strip(),
            ),
        ).strip()
    



    @staticmethod
    def validate_common_file_structure(
        df: pd.DataFrame,
        filename: str,
        file,
    ):
        errors = []
        flagged_rows = []
        warnings = []

        if file is not None:
            errors.extend(
                ReportUtils._validate_excel_structure(
                    file,
                    filename,
                )
            )

        errors.extend(
            ReportUtils._validate_empty_file(
                df,
                filename,
            )
        )

        errors.extend(
            ReportUtils._validate_single_facility(
                df,
                filename,
            )
        )

        df.columns = (
            df.columns
            .str.replace(
                ReportUtils._COLUMN_SPACE_PATTERN,
                " ",
                regex=True,
            )
            .str.strip()
        )

        return errors, flagged_rows, warnings
    
    
    @staticmethod
    def _validate_excel_structure(file, filename):

        errors = []

        try:
            file.file.seek(0)
            workbook = load_workbook(
                file.file,
                data_only=True,
            )

            if len(workbook.sheetnames) != 1:
                errors.append({
                    "file": filename,
                    "error": (
                        f"Workbook must contain only one sheet. "
                        f"Found: {workbook.sheetnames}"
                    )
                })

            worksheet = workbook[workbook.sheetnames[0]]

            hidden_rows = [
                row
                for row, dim in worksheet.row_dimensions.items()
                if dim.hidden
            ]

            hidden_columns = [
                col
                for col, dim in worksheet.column_dimensions.items()
                if dim.hidden
            ]

            if hidden_rows or hidden_columns:
                errors.append({
                    "file": filename,
                    "error": "Hidden rows or columns detected",
                    "hidden_rows": hidden_rows[:10],
                    "hidden_columns": hidden_columns[:10],
                })

            file.file.seek(0)

        except Exception as exc:
            errors.append({
                "file": filename,
                "error": f"Excel structure check failed: {exc}",
            })

        return errors
    

    @staticmethod
    def _validate_empty_file(df, filename):

        if df is None or df.dropna(how="all").empty:
            return [{
                "file": filename,
                "error": "File is empty",
            }]

        return []


    @staticmethod
    def _validate_single_facility(df, filename):

        facility_column = (
            "Facility Name"
            if "Facility Name" in df.columns
            else "Facility"
        )

        facilities = (
            df[facility_column]
            .dropna()
            .unique()
        )

        if len(facilities) <= 1:
            return []

        return [{
            "file": filename,
            "error": (
                f"Multiple facilities found: "
                f"{', '.join(facilities.tolist())}"
            ),
            "facilities_found": facilities.tolist(),
        }]
    

    _FACILITY_REPLACEMENTS = {
    "Confidence Maternity/Health care Services":
        "Confidence Maternity_Health care Services",
    }


    @classmethod
    def normalize_facility_column(
        cls,
        df: pd.DataFrame,
        replacements: dict[str, str],
    ) -> pd.DataFrame:

        facility_col = next(
            (
                column
                for column in ("Facility Name", "Facility")
                if column in df.columns
            ),
            None,
        )

        if facility_col is None:
            return df

        df[facility_col] = (
            df[facility_col]
            .astype(str)
            .str.strip()
            .replace(replacements)
        )

        return df
    

    @classmethod
    def run_validation(
        cls,
        df: pd.DataFrame,
        filename: str,
        file,
        *,
        facility_replacements: dict[str, str] | None = None,
        post_validator=None,
    ):

        result = ValidationResult()

        (
            common_errors,
            common_flagged_rows,
            common_warnings,
        ) = cls.validate_common_file_structure(
            df,
            filename,
            file,
        )

        result.errors.extend(common_errors)
        result.flagged_rows.extend(common_flagged_rows)
        result.warnings.extend(common_warnings)

        if result.errors:
            return (
                df,
                result.errors,
                result.flagged_rows,
                result.warnings,
            )

        if facility_replacements:
            cls.normalize_facility_column(
                df,
                facility_replacements,
            )

        if post_validator is not None:
            post_validator(
                df,
                filename,
                result,
            )

        return (
            df,
            result.errors,
            result.flagged_rows,
            result.warnings,
        )
    


    _FACILITY_NORMALIZATION = MappingProxyType({
        "demak": "Demak Clinic",
        "ikot ebak poly": "Ikot Ebak Poly Clinic",
        "lifecare": "LifeCare Clinic",
        "ntan ibiono eduwem": "Ntan Ibiono Eduwem Clinic",
        "priscon": "Priscon Clinic",
        "ubong abasi specialist": "Ubong Abasi Specialist Clinic",
        "uduak abasi": "Uduak Abasi Clinic",
        "university t": "University Teaching Hospital",
        "st patricks": "St Patricks Clinic",
        "first line": "First Line Clinic",
        "ogoja santa maria": "Ogoja Santa Maria Clinic",
        "mambo": "Mambo Clinic",
        "goldie": "Goldie Clinic",
    })

    @classmethod
    def normalize_facility_name(cls, name: str) -> str:
        if not name:
            return "Unknown"

        clean = str(name).strip()
        clean_lower = clean.lower()

        return next(
            (
                normalized
                for pattern, normalized in cls._FACILITY_NORMALIZATION.items()
                if pattern in clean_lower
            ),
            clean,
        )


@dataclass(slots=True)
class ValidationResult:
    errors: list = field(default_factory=list)
    flagged_rows: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    def warn(
        self,
        *,
        filename: str,
        rows: list[int],
        reason: str,
    ):
        if not rows:
            return

        self.flagged_rows.extend(
            {
                "index": row,
                "reason": reason,
            }
            for row in rows
        )

        self.warnings.append(
            {
                "file": filename,
                "warning": reason,
                "rows": rows,
            }
        )