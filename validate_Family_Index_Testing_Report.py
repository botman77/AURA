from validator import ReportUtils
def validate_Family_Index_Testing_Report(df, filename, file):
    return ReportUtils.run_validation(
        df,
        filename,
        file,
    )
