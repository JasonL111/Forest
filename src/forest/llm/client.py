"""HTTP client for llama-server over its Unix socket.

Only the standard library: ``http.client`` with an AF_UNIX socket.  There is
no TCP code here; the server never listens on a port (spec 4.1).
"""

from __future__ import annotations

import http.client
import json
import socket
from typing import Callable, Iterator


class ClientError(RuntimeError):
    pass


class AuthError(ClientError):
    pass


class UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, socket_path: str, timeout: float | None = 10):
        super().__init__("localhost", timeout=timeout)
        self._socket_path = socket_path

    def connect(self) -> None:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        if self.timeout is not None:
            s.settimeout(self.timeout)
        try:
            s.connect(self._socket_path)
        except OSError:
            s.close()
            raise
        self.sock = s


def health(socket_path: str, timeout: float = 2) -> int | None:
    """HTTP status of /health (200 ready, 503 loading), or None if unreachable."""
    conn = UnixHTTPConnection(socket_path, timeout)
    try:
        conn.request("GET", "/health")
        r = conn.getresponse()
        r.read()
        return r.status
    except (OSError, http.client.HTTPException):
        return None
    finally:
        conn.close()


def stream_chat(socket_path: str, key: str, messages: list[dict],
                should_stop: Callable[[], bool] = lambda: False,
                max_tokens: int | None = None, temperature: float | None = None,
                timeout: float = 120) -> Iterator[str]:
    """Yield text pieces of the answer as they arrive.

    Stopping (``should_stop`` returning True, or the caller abandoning the
    generator) closes the connection, which makes llama-server stop
    generating straight away.
    """
    body: dict = {"messages": messages, "stream": True}
    if max_tokens is not None:
        body["max_tokens"] = max_tokens
    if temperature is not None:
        body["temperature"] = temperature
    data = json.dumps(body).encode("utf-8")
    conn = UnixHTTPConnection(socket_path, timeout)
    try:
        conn.request("POST", "/v1/chat/completions", body=data, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        r = conn.getresponse()
        if r.status == 401:
            raise AuthError("推理进程拒绝了密钥")
        if r.status != 200:
            msg = _error_message(r.read())
            raise ClientError(f"推理进程返回 {r.status}" + (f"：{msg}" if msg else ""))
        while True:
            if should_stop():
                return
            line = r.readline()
            if not line:
                # Ended without [DONE]: the server went away mid-answer.
                raise ClientError("推理进程中途断开了，回答不完整")
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            payload = line[5:].strip()
            if payload == b"[DONE]":
                return
            try:
                chunk = json.loads(payload)
            except ValueError:
                continue
            if "error" in chunk:
                raise ClientError(_error_message(payload) or "推理出错")
            for choice in chunk.get("choices") or ():
                piece = (choice.get("delta") or {}).get("content")
                if piece:
                    yield piece
    except (OSError, http.client.HTTPException) as e:
        raise ClientError(f"和推理进程的连接断了（{type(e).__name__}）") from None
    finally:
        conn.close()


def _error_message(raw: bytes) -> str:
    """Pull a short message out of an error body.  Only the server's own
    message is kept; it never contains the prompt."""
    try:
        err = json.loads(raw).get("error")
    except (ValueError, AttributeError):
        return ""
    if isinstance(err, dict):
        return str(err.get("message", ""))[:200]
    return str(err)[:200] if err else ""
