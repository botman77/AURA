import app_cache
import pandas as pd
from validator import ReportUtils


def validate_AHD_Report(df, filename, file):
    key = app_cache.get_cache_key(filename)
    app_cache.DA[key] = df.copy()
    return ReportUtils.run_validation(
        df,
        filename,
        file,
        
    )
