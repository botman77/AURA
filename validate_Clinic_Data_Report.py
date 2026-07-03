from validator import ReportUtils
def validate_Clinic_Data_Report(df, filename, file):
    return ReportUtils.run_validation(
        df,
        filename,
        file,
    )
