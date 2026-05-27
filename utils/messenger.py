import requests
from config import Config
from utils.access_token import token_manager


class Messenger:
    def send_text_message(self, to_user, content, chat_type="single"):
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token_manager.get_token()}"
        data = {
            "touser": to_user,
            "msgtype": "text",
            "agentid": Config.AGENT_ID,
            "text": {"content": content},
        }
        response = requests.post(url, json=data)
        result = response.json()
        if result.get("errcode") != 0:
            raise Exception(f"Failed to send message: {result}")
        return result

    def send_group_text_message(self, chat_id, content):
        url = f"https://qyapi.weixin.qq.com/cgi-bin/appchat/send?access_token={token_manager.get_token()}"
        data = {
            "chatid": chat_id,
            "msgtype": "text",
            "text": {"content": content},
        }
        response = requests.post(url, json=data)
        result = response.json()
        if result.get("errcode") != 0:
            raise Exception(f"Failed to send group message: {result}")
        return result


messenger = Messenger()
