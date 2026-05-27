from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
import xml.etree.ElementTree as ET
from config import Config
from utils.crypto import crypt
from utils.ai_service import ai_service
from utils.messenger import messenger

app = FastAPI()


SYSTEM_PROMPT = """你是一个专业的企业微信AI客服助手。请用友好、专业的语气回答用户的问题。
回答要简洁明了，避免使用复杂术语。如果遇到无法回答的问题，请礼貌地说明并建议联系人工客服。"""


@app.get(Config.CALLBACK_URL)
async def verify_callback(msg_signature: str, timestamp: str, nonce: str, echostr: str):
    try:
        result = crypt.verify_url(msg_signature, timestamp, nonce, echostr)
        return PlainTextResponse(result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post(Config.CALLBACK_URL)
async def handle_callback(request: Request, msg_signature: str, timestamp: str, nonce: str):
    try:
        body = await request.body()
        decrypted_msg = crypt.decrypt_msg(msg_signature, timestamp, nonce, body)
        root = ET.fromstring(decrypted_msg)
        msg_type = root.findtext("MsgType")
        from_user = root.findtext("FromUserName")
        to_user = root.findtext("ToUserName")
        agent_id = int(root.findtext("AgentID", "0"))
        chat_type = root.findtext("ChatType", "single")

        if msg_type == "text" and agent_id == Config.AGENT_ID:
            content = root.findtext("Content", "").strip()
            if content:
                reply_content = ai_service.simple_chat(content, SYSTEM_PROMPT)
                if chat_type == "group":
                    chat_id = root.findtext("ChatId")
                    if chat_id:
                        messenger.send_group_text_message(chat_id, reply_content)
                else:
                    messenger.send_text_message(from_user, reply_content)

        return PlainTextResponse("success")
    except Exception as e:
        print(f"Error handling callback: {e}")
        return PlainTextResponse("success")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
