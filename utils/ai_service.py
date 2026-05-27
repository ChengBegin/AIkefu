import dashscope
from config import Config


class AIService:
    def __init__(self):
        dashscope.api_key = Config.DASHSCOPE_API_KEY
        self.default_model = "qwen-turbo"

    def chat(self, messages, model=None):
        if model is None:
            model = self.default_model
        response = dashscope.Generation.call(
            model=model,
            messages=messages,
            result_format="message",
        )
        if response.status_code == 200:
            return response.output.choices[0].message.content
        else:
            raise Exception(f"AI service error: {response}")

    def simple_chat(self, user_query, system_prompt=None):
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_query})
        return self.chat(messages)


ai_service = AIService()
