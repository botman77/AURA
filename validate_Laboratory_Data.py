from validator import ReportUtils
def validate_Laboratory_Data(df, filename, file):
    return ReportUtils.run_validation(
        df,
        filename,
        file,
    )

