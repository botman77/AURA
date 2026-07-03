from validator import ReportUtils
def validate_Client_verification(df, filename, file):
    return ReportUtils.run_validation(
        df,
        filename,
        file,
    )

    