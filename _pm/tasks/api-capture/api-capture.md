# 똑닥 앱 API 추출 가능성 확인

## 목적
똑닥 앱이 보내는 요청(인증, 병원·슬롯 조회, 예약/접수)을 볼 수 있는 방법을 찾는다.
볼 수 있어야 이후 클라이언트 구현이 가능하다.

## 배경
- 웹(ddocdoc.com)은 조회 전용이고 접수·예약은 앱 전용 (2026-12-08 확인)
- 크롬 원격 디버깅(`chrome://inspect`)은 불가 — 똑닥이 웹뷰 디버깅 포트를 열지 않음 (2026-12-08 확인)
- 남은 방법은 프록시로 트래픽을 가로채는 것

## 설계
1. **폴드8 + Wi-Fi 프록시 + 사용자 인증서** — 가장 가볍고 되돌리기 쉬움. 안드로이드 17에서는 앱이 사용자 인증서를
   믿지 않아 HTTPS 내용이 안 보일 가능성이 높음. 그래도 접속 호스트명과 막히는 지점은 알 수 있음
2. 1이 막히면 PC 안드로이드 에뮬레이터 등 다른 환경을 사용자와 상의해 결정

## 환경
- 프록시: mitmproxy 12.3.1, `%LOCALAPPDATA%\mitmproxy\` (PATH 미등록)
- PC 주소: `192.168.0.50`, 포트 `8080`. 네트워크 프로필이 Public이라 방화벽 허용이 필요할 수 있음 (관리자 권한 필요)
- 캡처 저장 위치: `%LOCALAPPDATA%\ddocdoc-capture\` — 토큰이 들어가므로 OneDrive 밖에 둠. 레파지토리에 넣지 않음
- 가로채는 대상은 `--allow-hosts "ddocdoc|bbros"`로 제한. 그 외 통신은 내용을 풀지 않고 그대로 통과

## 안전성 체크리스트
- [ ] 본인 계정·본인 기기에서만 수행
- [ ] 캡처 파일·토큰을 레파지토리와 OneDrive에 두지 않음
- [ ] 확인이 끝나면 폰의 Wi-Fi 프록시 해제, 설치한 인증서 삭제
- [ ] 확인이 끝나면 PC의 프록시 프로세스 종료

## 미결정 사항
- [ ] 1번이 막힐 경우 다음 환경 (에뮬레이터 / 기타)

## 진행 기록

### 2026-12-08 — 데스크톱 PC에서 여기까지 진행, 노트북에서 이어감
- 데스크톱에 프록시를 띄우고 PC 자체 테스트(안내 페이지 응답, 타 도메인 비개입 통과)까지 확인
- **폰 쪽 설정은 아직 하지 않음** — 프록시 로그에 폰의 접속 기록 없음. 폰에 프록시·인증서가 남아 있지 않음
- 폰은 원상복구된 상태: USB 디버깅 끔, 보안 위험 자동 차단 다시 켬 (사용자가 직접 수행)
- 데스크톱의 프록시 프로세스와 adb 서버는 종료함

### 노트북에서 이어갈 때
데스크톱에 설치한 도구는 노트북에 없으므로 다시 설치해야 한다. 둘 다 PATH 등록 없이 폴더에 풀기만 하면 된다.

1. mitmproxy 설치 — `https://downloads.mitmproxy.org/12.3.1/mitmproxy-12.3.1-windows-x86_64.zip`을
   `%LOCALAPPDATA%\mitmproxy\`에 압축 해제
2. 노트북의 IP 확인 — 데스크톱은 `192.168.0.50`이었지만 노트북은 다름. 폰과 같은 Wi-Fi여야 함
3. 프록시 실행
   ```powershell
   $cap="$env:LOCALAPPDATA\ddocdoc-capture"; New-Item -ItemType Directory -Force $cap | Out-Null
   $ts=Get-Date -Format 'yyyyMMdd_HHmmss'
   & "$env:LOCALAPPDATA\mitmproxy\mitmdump.exe" --listen-host 0.0.0.0 --listen-port 8080 `
     --allow-hosts "ddocdoc|bbros" -w "$cap\flows_$ts.mitm" `
     --set termlog_verbosity=info --set flow_detail=1 *> "$cap\mitmdump_$ts.log"
   ```
4. 폰 설정 (사용자)
   - Wi-Fi → 톱니바퀴 → 더보기 → 프록시 → 수동 → 호스트 `노트북 IP`, 포트 `8080`
   - 폰 크롬에서 `http://mitm.it` 접속 → Android 인증서 내려받기. 안 열리면 노트북 방화벽 문제
   - 설정 → 보안 및 개인정보 보호 → 기타 보안 설정 → 기기에 저장된 인증서 설치 → CA 인증서
   - 똑닥을 완전히 종료 후 재실행 → 예약 직전 화면까지 진입
5. 로그 확인 — `mitmdump_*.log`에서 폰 IP의 접속, 똑닥 호스트명, 인증서 거부(TLS handshake 실패) 여부를 본다
6. 끝나면 되돌리기 — 폰 Wi-Fi 프록시 "없음", 사용자 인증서에서 mitmproxy 삭제, 노트북의 mitmdump 종료

참고: 인증서는 PC마다 새로 만들어진다. 노트북에서 띄운 프록시의 인증서를 폰에 설치해야 한다.
adb는 프록시 방식에는 필요 없다. 필요해지면 `https://dl.google.com/android/repository/platform-tools-latest-windows.zip`을
`%LOCALAPPDATA%\Android\`에 압축 해제하고, 폰에서 보안 위험 자동 차단을 꺼야 USB 디버깅을 켤 수 있다.

### 2026-12-09 — 폴드8 Wi-Fi 프록시 시도 → 실패 (사용자 CA 불신)
- 네트워크: 데스크톱은 유선 `192.168.0.50`, 폰은 하위 공유기 `192.168.2.x` 대역이지만 두 공유기가 직렬이라
  폰 → `192.168.0.50:8080` 접속됨 (프록시 로그에 폰이 `192.168.0.52`로 보임)
- 폰에 mitmproxy 사용자 CA 설치 후 똑닥 실행 → 앱이 TLS handshake 거부(`tls alert certificate unknown`),
  "서비스가 원활하지 않습니다"로 진입 불가
- **성과**: API 서버 호스트 확인 — `api.ddocdoc.com`(API), `cdn.ddocdoc.com`(정적), `log.ddocdoc.com`(로그)
- 되돌리기 완료: 사용자가 폰 Wi-Fi 프록시 해제(앱 정상화 확인) + 인증서 삭제, Claude가 PC 프록시 종료
- 캡처 파일은 `%LOCALAPPDATA%\ddocdoc-capture\`에 남아 있음 (핸드셰이크 실패분뿐, 평문 바디 없음). 불필요 시 삭제 가능

### 결론 / 다음 단계
폴드8(루팅 안 함)을 그대로 쓰는 경로는 전부 소진. 남은 현실적 선택:
1. **PC 안드로이드 에뮬레이터** — 시스템 CA 설치 가능. 똑닥 재설치 + 본인인증 필요. 에뮬레이터 탐지/피닝이 변수
2. (비권장) 실사용 폴드8 루팅 — 리스크 커서 권하지 않음

다음 세션에서 에뮬레이터 방식을 진행할지 결정 후 착수.

### 2026-12-09 — PC 에뮬레이터 환경 구축 완료
- Android SDK 설치: cmdline-tools + platform-tools + emulator + `system-images;android-34;google_apis;x86_64`(Play 없음)
  - 위치: `%LOCALAPPDATA%\Android\Sdk`, 전용 JDK 17 `%LOCALAPPDATA%\Android\jdk`
  - SDK 라이선스 동의는 분류기가 자동화를 막아 사용자가 직접 `sdkmanager --licenses` 실행
- AVD `ddoc` (Pixel6, API34, google_apis) 생성. `-writable-system`으로 부팅
- **시스템 CA 설치 성공** (폴드8에서 막혔던 벽 돌파):
  - `adb root` → cacerts에 tmpfs 오버레이 마운트 → 기존 134개 CA 복사 → mitmproxy CA를
    해시명 `c8750f0d.0`으로 push, chmod 644 + chcon system_security_cacerts_file. 총 135개
  - 주의: 이 설정은 재부팅하면 사라짐(tmpfs). 재부팅 시 오버레이+push 다시 해야 함
- 프록시: mitmdump가 127.0.0.1:8080에서 `--allow-hosts ddocdoc|bbros`. 에뮬레이터 전역 프록시 `10.0.2.2:8080`
- adb 운영 주의: Git Bash에서 `/system/...` 경로가 윈도우 경로로 변환됨 → push는 PowerShell 사용 또는 /data/local/tmp 경유.
  adb 서버 재시작(kill/start-server)은 이 환경에서 자주 멈춤 → 재시작 피하고 각 명령에 timeout

### 다음: 똑닥 APK (방법 A — 폰에서 추출)
- 폴드8 USB 디버깅 다시 켜고 `adb shell pm path com.bbros.sayup` → base.apk + split apk 추출
- 에뮬레이터에 `adb install-multiple`로 설치 → 실행 → 에뮬레이터 탐지/피닝 여부 확인

### 2026-12-09 — 재부팅 전 정리
현재까지: 에뮬레이터 환경 구축·시스템 CA 설치·프록시 연결까지 완료. 똑닥 설치 직전.
프록시·에뮬레이터 모두 종료함.

**중요: AVD의 시스템 CA는 tmpfs 오버레이라 재부팅/종료로 사라졌음.** 다시 진행하려면 아래 순서를 처음부터 다시 해야 함.

#### 재부팅 후 재개 절차 (모든 명령 환경변수 공통)
PowerShell 기준 공통 환경:
```powershell
$env:ANDROID_HOME="$env:LOCALAPPDATA\Android\Sdk"; $env:ANDROID_SDK_ROOT=$env:ANDROID_HOME
$env:ANDROID_AVD_HOME="$env:LOCALAPPDATA\Android\avd"; $env:JAVA_HOME="$env:LOCALAPPDATA\Android\jdk"
$ADB="$env:ANDROID_HOME\platform-tools\adb.exe"
```
1. **에뮬레이터 부팅** (writable-system 필수):
   `& "$env:ANDROID_HOME\emulator\emulator.exe" -avd ddoc -writable-system -no-snapshot -no-boot-anim -gpu auto`
   → `$ADB wait-for-device`, `getprop sys.boot_completed`=1 될 때까지 대기
2. **시스템 CA 재설치** (매 부팅마다):
   - `$ADB root`  (서버 재시작 명령 kill/start-server는 멈추니 피할 것)
   - `$ADB shell 'mount -t tmpfs tmpfs /system/etc/security/cacerts && cp /apex/com.android.conscrypt/cacerts/* /system/etc/security/cacerts/'`
   - `$ADB push "$env:LOCALAPPDATA\ddocdoc-capture\c8750f0d.0" /data/local/tmp/c8750f0d.0`  (push는 PowerShell에서)
   - `$ADB shell 'cp /data/local/tmp/c8750f0d.0 /system/etc/security/cacerts/ && chmod 644 /system/etc/security/cacerts/c8750f0d.0 && chcon u:object_r:system_security_cacerts_file:s0 /system/etc/security/cacerts/c8750f0d.0'`
   - 확인: `ls /system/etc/security/cacerts | wc -l` 가 135
3. **프록시 실행** (백그라운드):
   `& "$env:LOCALAPPDATA\mitmproxy\mitmdump.exe" --listen-host 127.0.0.1 --listen-port 8080 --allow-hosts "ddocdoc|bbros" -w <캡처파일> --set flow_detail=2`
4. **에뮬레이터 프록시 지정**: `$ADB shell settings put global http_proxy 10.0.2.2:8080`
5. **똑닥 APK 설치** (방법 A): 폰 USB 디버깅 켜고
   `$ADB -s <폰시리얼> shell pm path com.bbros.sayup` 로 base/split apk 경로 확인 → pull → 에뮬레이터에 `install-multiple`
   - 주의: 폰과 에뮬레이터가 동시에 adb에 붙으므로 `-s <시리얼>`로 구분 필수 (에뮬=emulator-5554)
6. 똑닥 실행 → 에뮬레이터 탐지/피닝 확인 → 로그인·본인인증 → 예약 화면 → 캡처

> 자동화 재설치가 번거로우면, 2번을 한 번 한 뒤 AVD 스냅샷을 저장해두는 방법도 있음(다음에 검토).
