# 10 · 8bit 운영 실습 장애 리포트

코디세이의 공식 `agent-app-leak.zip` 실행 파일을 별도 Ubuntu x86-64 컨테이너에서 일반 사용자로 실행했다. 각 조건에서 새 컨테이너를 사용했다. 아래 결과는 해당 실습 앱의 동작을 설명하며, 기존 8bit 운영 서버의 장애 기록은 아니다.

```sh
docker run --rm --platform linux/amd64 --network none --memory 700m --cpus 2 \
  --mount "type=bind,source=$OFFICIAL_INPUT_DIR,target=/inputs,readonly" \
  --mount "type=bind,source=$PWD/coursework/10-performance-diagnosis,target=/lab,readonly" \
  ubuntu:24.04 bash /lab/sample.sh 50 100 false 12
```

`sample.sh` 인자는 순서대로 메모리 상한 MB, CPU 상한 %, 스레드 사용 여부, 관찰 초다. [실제 로그와 ps 출력 발췌](observations.md)에서 각 비교의 설정과 근거를 확인할 수 있다.

## 1. 메모리 보호 정책에 따른 종료

- **현상:** 50 MB 설정에서 6번째 표본에 종료됐다.
- **증거:** 앱은 Heap 25 MB와 50 MB를 기록했다. 50 MB에서 MemoryGuard가 자체 종료를 기록했다.
- **원인:** 실습 앱의 메모리 할당이 보호 상한에 닿았다. 프로세스 RSS와 앱이 보고한 Heap은 다른 수치다.
- **조치와 결과:** 175 MB로 조정한 짝 실험은 12초 시점까지 살아 있었고 RSS가 증가했다. 이 변경은 종료 시점을 늦추는 비교이며 메모리 증가 원인을 해결하지 않는다.

## 2. CPU 보호 정책에 따른 종료

- **현상:** CPU 상한 100%에서 앱이 26번째 표본에 종료됐다.
- **증거:** 대상 프로세스의 `ps` 표본과 별개로 앱 CpuWorker는 56.06%에서 임계 위반과 종료를 기록했다.
- **원인:** 운영체제 전체 사용률을 근거로 판정하지 않았다. 종료 직전 앱의 CpuWorker 로그가 보호 조치를 가리켰다.
- **조치와 결과:** 상한을 10%로 둔 짝 실험에서는 해당 수치에서 cooldown으로 전환했고 36초 관찰 창을 통과했다.

## 3. 스레드 교착

- **현상:** CPU 상한을 10%로 동일하게 둔 실험에서 스레드를 활성화하자 PID와 스레드는 남고 앱 로그 갱신이 중단됐다.
- **증거:** Thread 1이 Shared_Memory_A를 보유한 채 Socket_Pool_B를, Thread 2는 Socket_Pool_B를 보유한 채 Shared_Memory_A를 기다렸다. 두 작업 스레드가 계속 보이고 RSS와 CPU 표본은 거의 변하지 않았다.
- **원인:** 두 자원의 상호 배제와 서로 반대 방향의 보유 대기로 순환 대기가 성립했다. 이 결론은 실습 앱 로그와 스레드 표본에 근거한다.
- **조치와 결과:** 스레드 사용을 끄자 같은 36초 관찰 동안 로그가 계속 추가됐다.
