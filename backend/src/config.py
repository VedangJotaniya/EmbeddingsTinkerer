import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "a_very_secret_key"
    # Add other configuration variables here
    # For example, model path if it were configurable
    SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
