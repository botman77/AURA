import app_cache
import pandas as pd
from datetime import datetime
from parameter import ValidationRegistry
from validator import ReportUtils, WormHole, ValidationResult


def validate_hts(df, filename, file):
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
    dx = app_cache.DR.get(key)
    reason = ValidationRegistry.reason(6)  

    if dx is not None:

        _c = dx.copy()
        df = df.copy()

        _c[ValidationRegistry.column(19)] = (
            ValidationRegistry.get(
                _c,
                19,
            )
        )

        df[ValidationRegistry.column(19)] = (
            ValidationRegistry.get(
                df,
                19,
            )
        )

        if WormHole.has(
            df,
            19,
            22,
            23,
        ):

            x, y = ReportUtils.instance_period()

            invalid_mask = (
                lambda c: (
                    c[0].between(
                        x,
                        y,
                    )
                    &
                    c[1].eq("positive")
                )
            )(
                WormHole.fetch(
                    df,
                    22,
                    23,
                )
            )

            cos_T = (
                df.loc[invalid_mask]
                .assign(
                    original_index=lambda x: x.index,
                )
            )

            cot_T = (
                cos_T.loc[
                    ~cos_T[
                        ValidationRegistry.column(19)
                    ].isin(
                        _c[
                            ValidationRegistry.column(19)
                        ]
                    )
                ]
            )

            if not cot_T.empty:

                invalid_rows = (
                    cot_T[
                        "original_index"
                    ].tolist()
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
                    22,
                    23,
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