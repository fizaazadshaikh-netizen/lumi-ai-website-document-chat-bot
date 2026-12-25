
import requests


class APIClient:
    def __init__(self, base_url="http://127.0.0.1:8001"):
        self.base_url = base_url.rstrip("/")
        self.token = None

    def set_token(self, token):
        self.token = token

    def _headers(self):
        if not self.token:
            return {}

        return {
            "Authorization": f"Bearer {self.token}"
        }

    def register(self, email, password):
        return requests.post(
            f"{self.base_url}/api/auth/register",
            json={
                "email": email,
                "password": password
            },
            timeout=30
        )

    def login(self, email, password):
        return requests.post(
            f"{self.base_url}/api/auth/login",
            data={
                "username": email,
                "password": password
            },
            timeout=30
        )

    def upload_document(self, file):
        return requests.post(
            f"{self.base_url}/api/documents/upload",
            headers=self._headers(),
            files={
                "file": (
                    file.name,
                    file.getvalue(),
                    file.type
                )
            },
            timeout=120
        )

    def ingest_url(self, url):
        return requests.post(
            f"{self.base_url}/api/urls/ingest",
            headers=self._headers(),
            json={"url": url},
            timeout=120
        )

    def get_documents(self):
        return requests.get(
            f"{self.base_url}/api/documents/",
            headers=self._headers(),
            timeout=30
        )

    def delete_document(self, document_id):
        return requests.delete(
            f"{self.base_url}/api/documents/{document_id}",
            headers=self._headers(),
            timeout=30
        )

    def chat(self, question, conversation_id=None):
        return requests.post(
            f"{self.base_url}/api/chat/",
            headers=self._headers(),
            json={
                "question": question,
                "conversation_id": conversation_id
            },
            timeout=120
        )

    def get_conversations(self):
        return requests.get(
            f"{self.base_url}/api/conversations/",
            headers=self._headers(),
            timeout=30
        )

    def get_messages(self, conversation_id):
        return requests.get(
            f"{self.base_url}/api/conversations/{conversation_id}/messages",
            headers=self._headers(),
            timeout=30
        )
    def delete_conversation(self, conversation_id):
        return requests.delete(
            f"{self.base_url}/api/conversations/{conversation_id}",
            headers=self._headers(),
            timeout=30
        )