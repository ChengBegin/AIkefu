import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    CORP_ID = os.getenv("CORP_ID", "")
    AGENT_ID = int(os.getenv("AGENT_ID", "0"))
    SECRET = os.getenv("SECRET", "")
    TOKEN = os.getenv("TOKEN", "")
    ENCODING_AES_KEY = os.getenv("ENCODING_AES_KEY", "")
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
    CALLBACK_URL = os.getenv("CALLBACK_URL", "/wecom/callback")
    ACCESS_TOKEN_CACHE_FILE = os.getenv("ACCESS_TOKEN_CACHE_FILE", "access_token.json")
