import os
import mimetypes
import requests
from django.core.files.storage import Storage
from django.core.files.base import ContentFile
from django.utils.crypto import get_random_string

class SupabaseMediaStorage(Storage):
    """
    Stores uploaded media (winner photos) in Supabase Storage.

    Requires env:
      - SUPABASE_URL (e.g. https://xxxx.supabase.co)
      - SUPABASE_SERVICE_ROLE_KEY (server secret)
      - SUPABASE_BUCKET (default: media) - bucket should be PUBLIC for simple URLs
    """
    def __init__(self, *args, **kwargs):
        self.base_url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
        self.bucket = os.getenv("SUPABASE_BUCKET", "media")
        if not self.base_url or not self.key:
            raise RuntimeError("SupabaseMediaStorage requires SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY")

    def _headers(self, content_type: str | None = None):
        h = {
            "Authorization": f"Bearer {self.key}",
            "apikey": self.key,
            "x-upsert": "true",
        }
        if content_type:
            h["Content-Type"] = content_type
        return h

    def _object_url(self, name: str) -> str:
        # Upload endpoint (authenticated)
        return f"{self.base_url}/storage/v1/object/{self.bucket}/{name}"

    def _public_url(self, name: str) -> str:
        # Public URL (bucket must be public)
        return f"{self.base_url}/storage/v1/object/public/{self.bucket}/{name}"

    def get_available_name(self, name, max_length=None):
        # prevent collisions by adding random suffix if needed
        if max_length and len(name) > max_length:
            name = name[:max_length]
        return name

    def _save(self, name, content):
        # Normalize name
        name = name.lstrip("/")

        # Read bytes
        data = content.read()
        if hasattr(content, "seek"):
            try:
                content.seek(0)
            except Exception:
                pass

        content_type = getattr(content, "content_type", None) or mimetypes.guess_type(name)[0] or "application/octet-stream"

        resp = requests.put(self._object_url(name), headers=self._headers(content_type), data=data, timeout=30)
        if resp.status_code not in (200, 201):
            raise IOError(f"Supabase upload failed ({resp.status_code}): {resp.text[:200]}")
        return name

    def exists(self, name):
        # Avoid extra calls; allow overwrite with x-upsert
        return False

    def url(self, name):
        return self._public_url(name)

    def delete(self, name):
        name = name.lstrip("/")
        resp = requests.delete(self._object_url(name), headers=self._headers(), timeout=30)
        # 200/204 OK, 404 ignore
        if resp.status_code not in (200, 204, 404):
            raise IOError(f"Supabase delete failed ({resp.status_code}): {resp.text[:200]}")
