import os
import tomllib
from pathlib import Path

SECRETS = Path(__file__).parent / ".streamlit" / "secrets.toml"

def get_secret(name):
    if name in os.environ:
        return os.environ[name]
    if SECRETS.exists():                  # your laptop
        with open(SECRETS, "rb") as f:
            return tomllib.load(f)[name]
    import streamlit as st                # deployed app
    return st.secrets[name]