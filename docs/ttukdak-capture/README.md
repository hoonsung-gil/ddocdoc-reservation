# ttukdak 캡처 자료 (이관본)

폐기한 선행 레파지토리 `ttukdak`(2026-06)에서 쓸 만한 두 파일만 옮겨 둔 것입니다.

- `capture_guide.md` — mitmproxy + SSL 피닝 우회(objection/Frida)로 앱 트래픽을 캡처하는 절차
- `record_flows.py` — 똑닥 관련 호스트의 요청·응답을 JSONL로 남기는 mitmproxy addon

**실제로 실행해 본 적 없는 초안입니다.** ttukdak은 캡처 전에 중단되어 API·토큰·엔드포인트는 하나도 확보하지 못했습니다.
패키지명(`com.bbros.sayup`), 피닝 여부, 호스트 키워드(`ddocdoc`, `bbros`)는 모두 확인이 필요합니다.
가이드 안의 경로(`capture/…`, `src/ttukdak/…`, `_pm/tasks/ddocdoc-api-replay/`)는 옛 레파지토리 기준이라 이 레파지토리에는 없습니다.
