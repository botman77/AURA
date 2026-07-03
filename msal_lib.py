import msal
import os
import socket
import requests
from typing import List, Dict
from fastapi import FastAPI, UploadFile, File
from dotenv import load_dotenv
load_dotenv()
import time
import re
import requests
from parameter import ColumnConfig

CLIENT_ID = "1d0ff4e3-f01c-476d-8277-9efd8a6c9fdb"
CLIENT_SECRET = "iRc8Q~1j6G2uArd-gebUwQwZLdEiu2XiQXrjuaf1"
TENANT_ID = "99e2138a-db4f-43f7-8783-73dc730aec28"
DRIVE_ID = "b!AXvBSXXnJEq1KPEUgbFHXTp3DOtwn0ZHlpxO47wBC7z7bbOBFg0cQ53ZtyEixoAR"
BASE_FOLDER_PATH = "Documents/ECEWS ACE5"
FRONTEND_URL="http://localhost:3000,http://127.0.0.1:3000"
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["https://graph.microsoft.com/.default"]
GRAPH_BASE_URL="https://graph.microsoft.com/v1.0"
LIST_CHILDREN_TEMPLATE="/drives/{DRIVE_ID}/root:/{path}:/children"
UPLOAD_TEMPLATE="/drives/{DRIVE_ID}/root:/{folder_path}/{filename}:/content"
DELETE_TEMPLATE="/drives/{DRIVE_ID}/root:/{path}/{filename}"

def has_internet(timeout=2):
    try:
        # Try connecting to a reliable public DNS
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except Exception:
        return False
    

app_msal = None

def get_msal_app():
    global app_msal

    if app_msal is None:
        try:
            import msal
            app_msal = msal.ConfidentialClientApplication(
                CLIENT_ID,
                authority=AUTHORITY,
                client_credential=CLIENT_SECRET,
            )
        except Exception as e:
            return None
    return app_msal


def SpacePassX():
    if not has_internet():
        return {"error": "Poor or no internet connection"}

    try:
        app = get_msal_app()
        if app is None:
            return {"error": "Authentication service unavailable"}

        bootsrap = app.acquire_token_for_client(
            scopes=SCOPES 
        )

        if "access_token" not in bootsrap:
            return {"error": "Failed to get access token", "details": bootsrap}

        return bootsrap["access_token"]

    except Exception as e:
        return {"error": "Token request failed", "details": str(e)}


def mountSpaceX(path: str) -> List[str]:
    bootsrap = SpacePassX()
    if isinstance(bootsrap, dict):  
        return {
            "status": "error",
            "error": bootsrap["error"]
        }

    headers = {"Authorization": f"Bearer {bootsrap}"}
    endpoint = LIST_CHILDREN_TEMPLATE.format(
        DRIVE_ID=DRIVE_ID,
        path=path
    )

    url = f"{GRAPH_BASE_URL}{endpoint}"

    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return []

        items = response.json().get("value", [])
        return [item["name"].strip() for item in items if "folder" in item]

    except Exception as e:
        return []
    


async def spaceX(content, filename, folder_path):
    if not has_internet():
        return {
            "filename": filename,
            "status": "error",
            "error": "⚠️ Poor or no internet connection"
        }

    bootsrap = SpacePassX()
    if isinstance(bootsrap, dict):
        return {
            "filename": filename,
            "status": "error",
            "error": bootsrap.get("error", "Authentication failed")
        }

    headers = {
        "Authorization": f"Bearer {bootsrap}",
        "Content-Type": "application/octet-stream"
    }

    endpoint = UPLOAD_TEMPLATE.format(
        DRIVE_ID=DRIVE_ID,
        folder_path=folder_path,
        filename=filename
    )

    upload_url = f"{GRAPH_BASE_URL}{endpoint}"

    try:
        response = requests.put(upload_url, headers=headers, data=content)
        if response.status_code in [200, 201]:
            return {
                "filename": filename,
                "status": "uploaded"
            }

        try:
            error_data = response.json()
        except Exception:
            error_data = {}

        inner_code = error_data.get("error", {}).get("innerError", {}).get("code")

        if inner_code == "resourceLocked" or response.status_code == 423:
            return {
                "filename": filename,
                "status": "error",
                "error": "⚠️ File is currently open in OneDrive/Excel. Please close it and try again."
            }

        return {
            "filename": filename,
            "status": "error",
            "error": "❌ Upload failed. Please try again."
        }

    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        return {
            "filename": filename,
            "status": "error",
            "error": "⚠️ Network issue. Please check your internet connection."
        }

    except Exception:
        return {
            "filename": filename,
            "status": "error",
            "error": "❌ Unexpected error during upload"
        }


def clean_facility_name(filename: str):

    name = filename.replace(".xlsx", "").replace(".xls", "")

    name_lower = name.lower()
    cut_positions = [
        name_lower.find(k) for k in ColumnConfig.report_keywords if k in name_lower
    ]

    if cut_positions:
        cut_index = min(cut_positions)
        name = name[:cut_index]

    # remove dates
    name = re.sub(r"\d{4}-\d{2}-\d{2}", "", name)

    # remove (1), (2)
    name = re.sub(r"\(\d+\)", "", name)

    # clean spaces
    name = re.sub(r"\s+", " ", name).strip()
    return name



def drillSpaceX(state: str, filename: str):

    state_map = ColumnConfig.STATE_FACILITY_MAP_V2.get(state, {})

    filename_lower = filename.lower()

    best_match = None
    matched_lga = None

    for lga, facilities in state_map.items():

        facilities_sorted = sorted(
            facilities,
            key=len,
            reverse=True
        )

        for facility in facilities_sorted:

            facility_lower = facility.lower().strip()

            if facility_lower in filename_lower:

                best_match = facility
                matched_lga = lga

                break

        if best_match:
            break

    if not best_match:
        return {
            "facility_name": "Unknown Facility",
            "lga": "Unknown"
        }

    return {
        "facility_name": best_match,
        "lga": matched_lga
    }


def spinSpaceX(path: str, state: str):

    url = GRAPH_BASE_URL + LIST_CHILDREN_TEMPLATE.format(
        DRIVE_ID=DRIVE_ID,
        path=path
    )

    headers = {
        "Authorization": f"Bearer {SpacePassX()}"
    }

    files = []

    for attempt in range(3):

        try:

            current_url = url
            temp_files = []

            while current_url:

                res = requests.get(
                    current_url,
                    headers=headers,
                    timeout=15
                )

                if res.status_code != 200:
                    print(f"[GRAPH ERROR] {res.status_code}")
                    break

                data = res.json()

                items = data.get("value", [])

                for item in items:

                    if "file" not in item:
                        continue

                    raw_name = item.get("name")

                    if not raw_name:
                        continue

                    matched = drillSpaceX(
                        state,
                        raw_name
                    )

                    temp_files.append({
                        "name": matched["facility_name"],
                        "original_name": raw_name,
                        "size": item.get("size"),
                        "created_time": (
                            item.get("lastModifiedDateTime")
                            or item.get(
                                "fileSystemInfo",
                                {}
                            ).get("lastModifiedDateTime")
                        ),

                        "LGA": matched["lga"]
                    })


                current_url = data.get("@odata.nextLink")

            if temp_files:
                files = temp_files
                break

        except Exception as e:
            print(f"[REQUEST ERROR] {e}")

        time.sleep(1)

    return files