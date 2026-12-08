# Phase 0 — 트래픽 캡처 가이드

똑닥 앱(`com.bbros.sayup`)이 실제로 호출하는 내부 API를 캡처해
인증 토큰·엔드포인트·파라미터를 확보하는 단계입니다.

> ⚠️ 본인 계정·본인 기기에서만 수행하세요. 캡처 파일에는 인증 토큰 등 민감정보가 포함됩니다.
> `capture/flows/`는 .gitignore 되어 있으니 **절대 커밋하지 마세요.**

## 준비물

- 안드로이드 기기(루팅) 또는 루팅 가능한 안드로이드 에뮬레이터
- PC: Python + mitmproxy, objection(또는 frida-tools)
- 똑닥 앱 설치 + 본인인증/로그인 + 멤버십 활성 상태

## 1) mitmproxy 실행 (PC)

```bash
pip install mitmproxy
mitmweb -s capture/record_flows.py --listen-port 8080
```

## 2) 기기 프록시 + CA 인증서

- 기기 Wi-Fi 프록시를 `PC_IP:8080` 으로 설정
- 기기 브라우저로 `http://mitm.it` 접속 → mitmproxy CA를 **시스템 인증서**로 설치

## 3) SSL 피닝 우회

의료 앱은 보통 인증서 피닝이 걸려 있어 위 단계만으로는 트래픽이 안 보입니다.

**objection (간편):**
```bash
pip install objection
objection -g com.bbros.sayup explore
# 콘솔에서:
android sslpinning disable
```

**또는 Frida:**
```bash
pip install frida-tools
frida -U -f com.bbros.sayup -l frida-unpinning.js
# (Frida CodeShare의 "Universal Android SSL Pinning Bypass" 류 스크립트 사용)
```

## 4) 캡처

앱에서 **한 번** 평소처럼 수행합니다:
1. 병원 검색/선택
2. 가족 구성원 선택
3. 접수(또는 예약) 진행 → 완료

`record_flows.py`가 똑닥/비브로스 도메인 요청·응답을 `capture/flows/flows.jsonl`에 기록합니다.

## 5) 분석 (다음 단계 입력)

`capture/flows/flows.jsonl`에서 아래를 정리해 `_pm/tasks/ddocdoc-api-replay/`에 메모합니다:

- [ ] 인증: 토큰이 담기는 헤더 이름·형식(Bearer / cookie / custom), 만료·갱신 호출
- [ ] 필수 공통 헤더: User-Agent, app version, device id 등
- [ ] 엔드포인트: 병원 검색 / 가능 슬롯 조회 / 접수·예약 생성 / 확인
- [ ] 각 엔드포인트의 필수 파라미터(병원 id, member id, 슬롯 id, nonce/CSRF 등)

이 정보로 `src/ttukdak/client.py`의 `BASE_URL`·헤더·엔드포인트를 채웁니다.
