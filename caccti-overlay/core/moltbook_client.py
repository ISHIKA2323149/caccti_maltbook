import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("MOLTBOOK_URL")


class MoltbookClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def get_posts(self):
        response = requests.get(
            f"{BASE_URL}/api/v1/posts",
            headers=self.headers
        )
        return response.json()

    def create_post(self, title, content):
        payload = {
            "submolt": "general",
            "title": title,
            "content": content,
            "type": "text"
        }

        response = requests.post(
            f"{BASE_URL}/api/v1/posts",
            json=payload,
            headers=self.headers
        )

        return response.json()