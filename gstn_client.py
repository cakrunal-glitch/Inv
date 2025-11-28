# Placeholder GSTN client. Replace with your real endpoints and auth.
# IMPORTANT: Respect GSTN's Terms of Use and security practices.
import os
import httpx
from config import GSTN_BASE_URL, GSTN_API_KEY


def gstin_status_lookup(gstin):
    """
    Example placeholder: call GSTN/status endpoint to check if GSTIN is active.
    Returns: 'active', 'inactive' or None on error.
    """
    if not GSTN_BASE_URL or not GSTN_API_KEY:
        return None
    url = f"{GSTN_BASE_URL}/gstin/status/{gstin}"
    headers = {'Authorization': f'Bearer {GSTN_API_KEY}'}
    try:
        r = httpx.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            j = r.json()
            return j.get('status')
    except Exception:
        return None


def verify_irn(irn):
    """
    Placeholder function to verify IRN/IRP if you have IRP APIs.
    """
    return None
