"""Zero-dependency Python client for the zaikan.design REST API (stdlib only)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional


class ZaikanApiError(RuntimeError):
    """Raised when the zaikan API returns a non-2xx response."""

    def __init__(self, message: str, status: int, code: Optional[str] = None, details: Any = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.details = details


class ZaikanClient:
    """Minimal stdlib-only client for https://api.zaikan.design/v1."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.zaikan.design/v1", timeout: float = 30.0) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, body: Optional[Dict[str, Any]] = None, require_auth: bool = False) -> Any:
        if require_auth and not self.api_key:
            raise ValueError("API key required. Create a free test key (im_test_...) at https://zaikan.design/agent")

        headers: Dict[str, str] = {"Accept": "application/json", "User-Agent": "zaikan-sdk-py/0.1.0"}
        data: Optional[bytes] = None
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(f"{self.base_url}{path}", data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else None
            except json.JSONDecodeError:
                payload = raw
            err = payload.get("error", {}) if isinstance(payload, dict) else {}
            raise ZaikanApiError(
                err.get("message") or f"Request failed ({exc.code})",
                status=exc.code,
                code=err.get("code"),
                details=payload,
            ) from exc

        payload = json.loads(raw) if raw else None
        if isinstance(payload, dict) and "data" in payload:
            return payload["data"]
        return payload

    def list_models(self) -> Dict[str, Any]:
        """Public: fetch enabled model catalog, pricing, and 24h health."""
        return self._request("GET", "/models")

    def estimate(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Public: estimate exact credits for one configuration (free)."""
        return self._request("POST", "/models/estimate", body=params)

    def estimate_batch(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Public: compare credit estimates across multiple configurations (free)."""
        return self._request("POST", "/models/estimates", body={"items": items})

    def presign_upload(self, file_name: str, mime: str, size_bytes: int, kind: str = "image") -> Dict[str, Any]:
        """Mint a 15-minute presigned upload URL for a local image or video."""
        return self._request(
            "POST",
            "/uploads/presign",
            body={"fileName": file_name, "mime": mime, "sizeBytes": size_bytes, "kind": kind},
            require_auth=True,
        )

    def create_task(
        self,
        model_id: str,
        params: Dict[str, Any],
        expected_credits: Optional[int] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Submit an image, video, or editing task."""
        body: Dict[str, Any] = {"modelId": model_id, "params": params}
        if expected_credits is not None:
            body["expectedCredits"] = expected_credits
        if idempotency_key is not None:
            body["idempotencyKey"] = idempotency_key
        return self._request("POST", "/tasks/create", body=body, require_auth=True)

    def get_task(self, task_id: str) -> Dict[str, Any]:
        """Fetch current task status, credit split, and asset info."""
        return self._request("GET", f"/tasks/{urllib.parse.quote(task_id, safe='')}", require_auth=True)

    def wait_for_task(self, task_id: str, interval: float = 2.5, timeout: float = 600.0) -> Dict[str, Any]:
        """Poll until task hits succeeded, failed, refunded, or blocked."""
        started = time.monotonic()
        while True:
            result = self.get_task(task_id)
            status = result.get("task", {}).get("status")
            if status in ("succeeded", "failed", "refunded", "blocked"):
                return result
            if time.monotonic() - started >= timeout:
                raise TimeoutError(f"Timed out waiting for task {task_id} after {timeout}s")
            time.sleep(interval)
