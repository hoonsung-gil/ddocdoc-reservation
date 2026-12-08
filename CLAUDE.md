<!-- 이 파일은 Claude Code가 대화 시작 시 자동으로 읽습니다 -->

## 글로벌 설정 로드

컨텍스트에 "Global CLAUDE.md"(상호작용 규칙 · `_pm/` 프로젝트 관리 · Git 커밋 정책) 내용이 보이지 않으면
`_claude/CLAUDE_GLOBAL.md`를 Read 도구로 먼저 읽을 것.
(작업 PC에서는 상위 폴더 `../CLAUDE.md`가 같은 내용을 자동 로드하므로 다시 읽지 않아도 됨)

- GCM이 가리키는 `_claude/prompts/multi_review.md`는 이 레파지토리에서 `_claude/prompts/review.md`임
- `_claude/`는 형제 레파지토리에서 가져온 복사본 — 출처는 아래 "형제 레파지토리" 참고

## 프로젝트 정의: 똑닥 자동예약 에이전트

**똑닥**(병원 예약·접수 앱)에서 **본인 계정으로 본인·가족의 진료 예약/접수를 자동으로 잡는** 개인용 도구.
캠핏 자동예약(`../campsite-reservation-agent`)과 같은 형태로 만든다:
대상 정의 파일 → 오픈 시각 대기 → 가용 폴링 → 예약 요청 → 알림.

### 사용 범위 (고정 전제)
- 본인 계정 · 본인 및 등록된 가족 한정. 타인 대리 접수, 대량 접수, 슬롯 재판매는 범위 밖
- 폴링·재시도 간격은 서버에 부담을 주지 않는 수준으로 제한
- 토큰 · 캡처 파일 · 가족 인적사항(이름, 생년월일 등)은 절대 커밋하지 않음

### 캠핏과의 차이
| 항목 | 캠핏 | 똑닥 |
|------|------|------|
| 클라이언트 | PC 웹 있음 | 모바일 앱 전용 (PC 미지원) |
| API 파악 | 브라우저 DevTools / Playwright intercept | **앱 트래픽에서 직접 추출해야 함** |
| 토큰 확보 | PC 브라우저 로그인 → `get_token.py` / 북마클릿 | 앱 세션에서 추출 (방법 미정) |
| 요청 위장 | 브라우저 UA · Origin · Referer | 앱 UA · 앱 버전 · 기기 식별 헤더 (캡처로 확인) |
| 예약 대상 | 캠핑장 → 존 → 서브사이트 × 날짜 | 병원 → 진료실/의사 → 시간 슬롯 × 가족 구성원 |
| 결제 | 즉시결제 / 계좌이체 | 예약 단계에 결제 없음 (추정, 확인 필요) |

→ 캠핏에서 재사용하는 것은 **실행 구조**(targets 파일, 오픈 대기·폴링 루프, 알람, 텔레그램, `.env` 토큰 관리)이고,
**API 스펙과 인증은 전부 새로 파악**해야 한다. 그래서 첫 관문은 API 추출이다.

### 현재 상태
- 문서만 있는 초기 상태. 코드 없음, API 스펙 미확보
- 아래는 전부 **미확인** — 캡처 전까지 사실로 취급하지 말 것
  - API 베이스 URL, 인증 방식(Bearer/쿠키/커스텀 헤더), 토큰 수명·갱신
  - SSL 피닝 여부, 루팅·에뮬레이터 탐지 여부, 앱이 네이티브인지 WebView 기반인지
  - 접수(당일 대기 등록)와 예약(시간 지정)의 API 차이

### 확인된 사실 (2026-12-08 조사)
- **웹에서는 접수·예약 불가.** ddocdoc.com은 병원 정보 조회 전용이고, 공식 안내(`/llms.txt`, 병원 상세 페이지)에
  "실제 접수·예약은 똑닥 앱에서 진행"이라고 명시. 웹에는 환자 로그인이 없고 버튼은 앱 설치 링크(`abr.ge`)로 연결
- 안드로이드 패키지명은 `com.bbros.sayup` (홈페이지의 Play 스토어 링크로 확인), iOS 앱 ID는 `1014889755`
- 웹에서 로그인 없이 얻을 수 있는 것: 병원 검색 `ddocdoc.com/search/hospital?keyword=…`,
  병원 상세 `ddocdoc.com/hospital/{병원ID}` (진료시간, "똑닥 이용: 순번 접수 / 시간 예약" 여부).
  `Accept: text/markdown` 헤더를 주면 마크다운으로 응답. 병원ID는 24자리 16진수
  - 이 병원ID가 앱 API에서도 같은 값으로 쓰이는지는 미확인 (추정)
- **크롬 원격 디버깅(`chrome://inspect`)으로는 앱 요청을 볼 수 없음.** 갤럭시 Z 폴드8(SM-F971N, 안드로이드 17),
  똑닥 11.15.0에서 예약 직전 화면까지 띄운 상태로 조회해도 똑닥의 웹뷰 디버깅 포트가 열리지 않음 (크롬 것만 존재)
- **폴드8 + Wi-Fi 프록시(사용자 CA 인증서)도 불가.** 인증서를 사용자 CA로 설치했으나 앱이 신뢰하지 않아
  TLS handshake 실패(`tls alert certificate unknown`)로 전부 끊김. 앱이 "서비스가 원활하지 않습니다"로 뜸.
  안드로이드 7+ 는 앱이 사용자 CA를 기본 불신 → 폴드8(루팅 안 함)을 그대로 쓰는 경로는 종료
- **API 서버는 `api.ddocdoc.com`** (HTTPS). 그 외 `cdn.ddocdoc.com`(정적), `log.ddocdoc.com`(로그). 호스트만 확인됐고 내용은 못 봄
- 인증서 피닝 여부는 아직 모름 — 사용자 CA 불신 단계에서 먼저 막혀 거기까지 도달 못 함
- 도구(adb, mitmproxy)는 PC별로 `%LOCALAPPDATA%`에 설치하며 레파지토리에 없음. 설치·실행 절차는 `_pm/tasks/api-capture/`

### 예정 구조 (캠핏 대응, 확정 아님)
| 캠핏 | 똑닥 (예정) | 역할 |
|------|-------------|------|
| `camfit/auth.py` | `ddocdoc/auth.py` | `.env` 토큰 로드, 만료 확인 |
| `camfit/fetcher.py`, `camps.json` | `ddocdoc/fetcher.py`, `hospitals.json` | 병원·진료실·가족 구성원 ID 수집 |
| `camfit/availability.py` | `ddocdoc/availability.py` | 슬롯 가용 조회 |
| `camfit/booking.py` | `ddocdoc/booking.py` | 예약/접수 요청 |
| `targets.json` + `run.py` | 동일 | 오픈 대기 → 폴링 → 예약 → 알람 |
| `watch_cancel.py` | 동일 | 취소분 감시 (알림 전용) |
| `get_token.py`, `paste_token.py` | 캡처 도구 (형태 미정) | 토큰 확보 |

### 형제 레파지토리 (참고용, 읽기 전용으로 취급)
- `../campsite-reservation-agent` — 캠핏 자동예약. 구조·실행 흐름의 원본. `_claude/CLAUDE_GLOBAL.md` 출처
- `../claude-code-config` — `_claude/prompts/`(plan, review) 출처

### 선행 시도 (폐기됨)
- `ttukdak` — 2026-06 똑닥 선행 레파지토리. 스캐폴딩만 하고 트래픽 캡처 전에 중단, API는 하나도 확보 못 함. 2026-12-08 폐기
- 캡처 가이드와 mitmproxy addon만 `docs/ttukdak-capture/`로 이관 (실행해 본 적 없는 초안)
