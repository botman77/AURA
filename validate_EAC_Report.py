from validator import ReportUtils
def validate_EAC_Report(df, filename, file):
    return ReportUtils.run_validation(
        df,
        filename,
        file,
    )
