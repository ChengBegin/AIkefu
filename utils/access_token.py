import json
import time
import requests
from config import Config


class AccessTokenManager:
    def __init__(self):
        self.token = None
        self.expires_at = 0
        self.cache_file = Config.ACCESS_TOKEN_CACHE_FILE
        self._load_from_cache()

    def _load_from_cache(self):
        try:
            with open(self.cache_file, "r") as f:
                data = json.load(f)
                self.token = data.get("token")
                self.expires_at = data.get("expires_at", 0)
        except FileNotFoundError:
            pass

    def _save_to_cache(self):
        data = {"token": self.token, "expires_at": self.expires_at}
        with open(self.cache_file, "w") as f:
            json.dump(data, f)

    def _refresh_token(self):
        url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={Config.CORP_ID}&corpsecret={Config.SECRET}"
        response = requests.get(url)
        result = response.json()
        if result.get("errcode") == 0:
            self.token = result["access_token"]
            self.expires_at = time.time() + result["expires_in"] - 300
            self._save_to_cache()
        else:
            raise Exception(f"Failed to get access token: {result}")

    def get_token(self):
        if not self.token or time.time() >= self.expires_at:
            self._refresh_token()
        return self.token


token_manager = AccessTokenManager()
