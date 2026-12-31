# SPDX-License-Identifier: MIT
"""Minimal OpenAI-compatible chat client for GitHub Models (or any compatible endpoint).

* In GitHub Actions the built-in GITHUB_TOKEN works when the workflow grants `models: read`.
* With no token, `available()` is False and callers fall back to deterministic rules,
  so the platform never depends on an AI service being up.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

ENDPOINT = os.getenv("LLM_ENDPOINT", "https://models.github.ai/inference/chat/completions")
CATALOG = os.getenv("LLM_CATALOG", "https://models.github.ai/catalog/models")
PREFERRED = ("openai/gpt-5-mini", "openai/gpt-4.1-mini", "openai/gpt-4o-mini", "openai/gpt-4.1")


class LLMUnavailable(RuntimeError):
    pass


def describe(resp: httpx.Response) -> str:
    """Short, log-safe description of a reply, so a failed call says what actually came back."""
    kind = resp.headers.get("content-type", "no content type")
    body = resp.text[:200].replace("\n", " ") or "empty body"
    return f"HTTP {resp.status_code} from {resp.url}, {kind}: {body}"


class LLMClient:
    def __init__(self, token: str | None = None, model: str | None = None, timeout: float = 60):
        self.token = token if token is not None else os.getenv("GITHUB_TOKEN", "")
        self._model = model or os.getenv("LLM_MODEL")
        self.timeout = timeout

    def available(self) -> bool:
        return bool(self.token) and os.getenv("LLM_DISABLED") != "1"

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    @property
    def model(self) -> str:
        if self._model:
            return self._model
        try:
            resp = httpx.get(
                CATALOG, headers=self._headers(), timeout=self.timeout, follow_redirects=True
            )
            resp.raise_for_status()
            ids = {m.get("id") for m in resp.json()}
            self._model = next((m for m in PREFERRED if m in ids), None) or next(
                (i for i in sorted(ids) if i and i.startswith("openai/")), PREFERRED[-1]
            )
        except (httpx.HTTPError, ValueError):
            self._model = PREFERRED[-1]
        return self._model

    def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> dict[str, Any]:
        if not self.available():
            raise LLMUnavailable("no token configured")
        body: dict[str, Any] = {"model": self.model, "messages": messages}
        if tools:
            body["tools"] = tools
        try:
            resp = httpx.post(
                ENDPOINT,
                headers=self._headers(),
                json=body,
                timeout=self.timeout,
                follow_redirects=True,
            )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMUnavailable(str(exc)) from exc
        try:
            message = resp.json()["choices"][0]["message"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMUnavailable(f"unexpected response shape: {exc} ({describe(resp)})") from exc
        if not isinstance(message, dict):
            raise LLMUnavailable("unexpected response shape: message is not an object")
        return message
