import re

DA = {}
DR = {}
HTS_CACHE = {}
DM = {}

def get_cache_key(filename):
    filename = filename.lower()
    filename = filename.replace("radet", "")
    filename = filename.replace("ahd", "")
    filename = filename.replace("hts", "")
    filename = filename.replace("pepfar", "")
    filename = filename.replace("maternal cohort", "")
    filename = filename.replace("pmtct", "")
    filename = filename.replace(".xlsx", "")
    filename = filename.replace(".xls", "")
    filename = re.sub(r"\d{4}-\d{2}-\d{2}", "", filename)
    filename = filename.replace("_", " ")
    filename = re.sub(r"\s+", " ", filename).strip()
    return filename