"""mitmproxy addon — 똑닥/비브로스 트래픽만 골라 JSONL로 기록.

실행:
    mitmweb -s capture/record_flows.py --listen-port 8080

기록 위치: capture/flows/flows.jsonl  (.gitignore 됨)
주의: 인증 토큰 등 민감정보 포함. 절대 커밋 금지.
"""
from __future__ import annotations

import json
from pathlib import Path

from mitmproxy import http

# 똑닥/비브로스 관련 호스트만 기록 (캡처 중 누락되면 키워드 추가)
TARGET_HOST_KEYWORDS = ("ddocdoc", "bbros")

OUT_DIR = Path(__file__).resolve().parent / "flows"
OUT_DIR.mkdir(exist_ok=True)
OUT_FILE = OUT_DIR / "flows.jsonl"


def _is_target(host: str) -> bool:
    host = (host or "").lower()
    return any(k in host for k in TARGET_HOST_KEYWORDS)


def response(flow: http.HTTPFlow) -> None:
    if not _is_target(flow.request.pretty_host):
        return

    record = {
        "method": flow.request.method,
        "url": flow.request.pretty_url,
        "request_headers": dict(flow.request.headers),
        "request_body": flow.request.get_text(strict=False),
        "status": flow.response.status_code if flow.response else None,
        "response_headers": dict(flow.response.headers) if flow.response else {},
        "response_body": flow.response.get_text(strict=False) if flow.response else None,
    }
    with OUT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
