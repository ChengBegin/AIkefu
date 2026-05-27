import base64
import struct
import hashlib
import time
from Crypto.Cipher import AES
from config import Config


class WXBizMsgCrypt:
    def __init__(self):
        self.token = Config.TOKEN
        self.encoding_aes_key = Config.ENCODING_AES_KEY
        self.corp_id = Config.CORP_ID
        self.key = base64.b64decode(self.encoding_aes_key + "=")

    def _generate_random_str(self):
        import random
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        return "".join(random.choice(chars) for _ in range(16))

    def _encrypt(self, text):
        random_str = self._generate_random_str()
        msg_len = struct.pack("!I", len(text))
        content = random_str.encode("utf-8") + msg_len + text.encode("utf-8") + self.corp_id.encode("utf-8")
        block_size = 32
        padding = block_size - len(content) % block_size
        padding = chr(padding) * padding
        content += padding.encode("utf-8")
        cipher = AES.new(self.key, AES.MODE_CBC, self.key[:16])
        encrypted = cipher.encrypt(content)
        return base64.b64encode(encrypted).decode("utf-8")

    def _decrypt(self, encrypted_text):
        cipher = AES.new(self.key, AES.MODE_CBC, self.key[:16])
        decrypted = cipher.decrypt(base64.b64decode(encrypted_text))
        padding = decrypted[-1]
        decrypted = decrypted[:-padding]
        random_str = decrypted[:16]
        msg_len = struct.unpack("!I", decrypted[16:20])[0]
        msg_content = decrypted[20 : 20 + msg_len].decode("utf-8")
        from_corp_id = decrypted[20 + msg_len :].decode("utf-8")
        if from_corp_id != self.corp_id:
            raise Exception("Invalid CorpID")
        return msg_content

    def _get_sha1(self, token, timestamp, nonce, encrypt):
        sort_list = [token, timestamp, nonce, encrypt]
        sort_list.sort()
        sha = hashlib.sha1()
        sha.update("".join(sort_list).encode("utf-8"))
        return sha.hexdigest()

    def verify_url(self, msg_signature, timestamp, nonce, echostr):
        signature = self._get_sha1(self.token, timestamp, nonce, echostr)
        if signature != msg_signature:
            raise Exception("Invalid signature")
        return self._decrypt(echostr)

    def decrypt_msg(self, msg_signature, timestamp, nonce, post_data):
        import xml.etree.ElementTree as ET
        root = ET.fromstring(post_data)
        encrypt = root.find("Encrypt").text
        signature = self._get_sha1(self.token, timestamp, nonce, encrypt)
        if signature != msg_signature:
            raise Exception("Invalid signature")
        return self._decrypt(encrypt)

    def encrypt_msg(self, reply_msg, timestamp=None, nonce=None):
        import xml.etree.ElementTree as ET
        if timestamp is None:
            timestamp = str(int(time.time()))
        if nonce is None:
            nonce = self._generate_random_str()
        encrypt = self._encrypt(reply_msg)
        signature = self._get_sha1(self.token, timestamp, nonce, encrypt)
        xml_template = """<xml>
<Encrypt><![CDATA[%(encrypt)s]]></Encrypt>
<MsgSignature><![CDATA[%(signature)s]]></MsgSignature>
<TimeStamp>%(timestamp)s</TimeStamp>
<Nonce><![CDATA[%(nonce)s]]></Nonce>
</xml>"""
        return xml_template % {
            "encrypt": encrypt,
            "signature": signature,
            "timestamp": timestamp,
            "nonce": nonce,
        }


crypt = WXBizMsgCrypt()
