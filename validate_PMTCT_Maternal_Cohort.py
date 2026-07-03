import app_cache
import pandas as pd
from datetime import datetime
from validator import ReportUtils, WormHole, ValidationResult
from parameter import ValidationRegistry


def validate_PMTCT_Maternal_Cohort(df, filename, file):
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
    key = app_cache.get_cache_key(filename)
    app_cache.DM[key] = df.copy()
    reason = ValidationRegistry.reason(1)

    if WormHole.has(df, 6, 7, 8):

        cutoff_date = (
            pd.Timestamp.today().normalize()
            - pd.DateOffset(months=18)
        )

        invalid_mask = (
            lambda c: (
                (c[0] == "alive")
                & c[1].notna()
                & (c[1] >= cutoff_date)
                & c[2].isna()
            )
        )(
            WormHole.fetch(
                df,
                6,
                7,
                8,
            )
        )

        invalid_rows = WormHole.locate(
            df,
            invalid_mask,
        )

        result.warn(
            filename=filename,
            rows=invalid_rows,
            reason=reason,
        )

    else:

        missing = [
            ValidationRegistry.column(code)
            for code in (6, 7, 8)
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    f"Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )


    reason = ValidationRegistry.reason(2)

    if WormHole.has(
        df,
        6,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
    ):

        x, y = ReportUtils.instance_period()

        invalid_mask = (
            lambda c: (
                c[0].eq("alive")
                & c[1].notna()
                & c[2].eq("positive")
                & c[3].notna()
                & c[4].eq("positive")
                & c[5].notna()
                & c[5].between(x, y)
                & c[6].eq("positive")
                & c[7].isna()
            )
        )(
            WormHole.fetch(
                df,
                6,
                9,
                10,
                11,
                12,
                13,
                14,
                15,
            )
        )

        invalid_rows = WormHole.locate(
            df,
            invalid_mask,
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
                6,
                9,
                10,
                11,
                12,
                13,
                14,
                15,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    f"Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    reason = ValidationRegistry.reason(3)

    if WormHole.has(
        df,
        6,
        7,
        16,
    ):
        
        x, y = ReportUtils.instance_period()

        invalid_mask = (
            lambda c: (
                c[0].eq("alive")
                & c[1].notna()
                & c[1].between(x, y)
                & c[2].isna()
            )
        )(
            WormHole.fetch(
                df,
                6,
                7,
                16,
            )
        )

        invalid_rows = WormHole.locate(
            df,
            invalid_mask,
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
                6,
                7,
                16,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    f"Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )

    reason = ValidationRegistry.reason(4)

    if WormHole.has(
        df,
        17,
        7,
        18,
    ):

        today = pd.Timestamp.today().normalize()

        invalid_mask = (
            lambda c: (
                (
                    c[0].notna()
                    & (
                        (
                            today
                            - c[0]
                        ).dt.days
                        > 294
                    )
                )
                & c[1].isna()
                & ~c[2].isin(
                    (
                        "transitioned to art clinic",
                        "transferred out",
                        "died",
                    )
                )
            )
        )(
            WormHole.fetch(
                df,
                17,
                7,
                18,
            )
        )

        invalid_rows = WormHole.locate(
            df,
            invalid_mask,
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
                17,
                7,
                18,
            )
            if not WormHole.has(df, code)
        ]

        result.errors.append(
            {
                "file": filename,
                "error": (
                    f"Missing columns: "
                    f"{', '.join(missing)}"
                ),
            }
        )
