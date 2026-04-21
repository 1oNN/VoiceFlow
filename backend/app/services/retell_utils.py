# backend/app/services/retell_utils.py
from retell import Retell

def build_retell_client(api_key: str) -> Retell:
    if not api_key:
        raise RuntimeError("RETELL_API_KEY not provided.")
    return Retell(api_key=api_key)
