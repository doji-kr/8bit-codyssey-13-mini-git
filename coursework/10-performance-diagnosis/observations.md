# 10 · 관제 자료 발췌

실제 실행의 조건, 프로세스 표본, 앱 로그를 함께 기록했다. 출력에서 무관한 줄은 생략했다.

## 메모리 상한 50 MB

```text
MEMORY_LIMIT=50 CPU_MAX_OCCUPY=100 MULTI_THREAD_ENABLE=false sampling=12s
sec pid tid cpu_percent rss_KiB state wait_channel executable
1    27    27 12.8  3888 S    -      agent-app-leak
1    28    28 25.2 29248 SN   -      agent-app-leak
2    27    27  6.2  3888 S    -      agent-app-leak
2    28    28 11.3 29248 SN   -      agent-app-leak
…
2    27    27  6.2  3888 S    -      agent-app-leak
2    28    28 11.3 29248 SN   -      agent-app-leak
3    27    27  4.1  3888 S    -      agent-app-leak
3    28    28  8.3 54852 SN   -      agent-app-leak
4    27    27  3.1  3888 S    -      agent-app-leak
4    28    28  6.1 54852 SN   -      agent-app-leak
5    27    27  2.4  3888 S    -      agent-app-leak
5    28    28  4.8 54852 SN   -      agent-app-leak
…
process exited at sample 6
2026-12-10 12:30:46,145 [INFO] [MemoryWorker] Current Heap: 25MB
2026-12-10 12:30:49,185 [INFO] [MemoryWorker] Current Heap: 50MB
2026-12-10 12:30:49,185 [CRITICAL] [MemoryGuard] Memory limit exceeded (50MB >= 50MB) / (Recommend Over 256MB)
2026-12-10 12:30:49,185 [CRITICAL] [MemoryGuard] Self-terminating process 28 to prevent system instability.
```

## 메모리 상한 175 MB

```text
MEMORY_LIMIT=175 CPU_MAX_OCCUPY=100 MULTI_THREAD_ENABLE=false sampling=12s
sec pid tid cpu_percent rss_KiB state wait_channel executable
1    27    27  9.8  3892 S    -      agent-app-leak
1    28    28 23.0 29260 SN   -      agent-app-leak
2    27    27  4.8  3892 S    -      agent-app-leak
2    28    28 10.7 29260 SN   -      agent-app-leak
…
10    27    27  0.9  3892 S    -      agent-app-leak
10    28    28  2.3 106072 SN  -      agent-app-leak
11    27    27  0.8  3892 S    -      agent-app-leak
11    28    28  2.4 131676 SN  -      agent-app-leak
12    27    27  0.7  3892 S    -      agent-app-leak
12    28    28  2.2 131676 SN  -      agent-app-leak
27 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
28 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
…
process still present at observation deadline
2026-12-10 12:30:53,019 [INFO] [MemoryWorker] Current Heap: 25MB
2026-12-10 12:30:56,030 [INFO] [MemoryWorker] Current Heap: 50MB
2026-12-10 12:30:59,049 [INFO] [MemoryWorker] Current Heap: 75MB
2026-12-10 12:31:02,092 [INFO] [MemoryWorker] Current Heap: 100MB
```

## CPU 상한 100%

```text
MEMORY_LIMIT=512 CPU_MAX_OCCUPY=100 MULTI_THREAD_ENABLE=false sampling=48s
sec pid tid cpu_percent rss_KiB state wait_channel executable
1    27    27 15.5  3888 S    -      agent-app-leak
1    28    28 27.9 29248 SN   -      agent-app-leak
2    27    27  7.3  3888 S    -      agent-app-leak
2    28    28 12.0 29248 SN   -      agent-app-leak
…
22    27    27  0.6  3888 S    -      agent-app-leak
22    28    28  1.9 29388 SN   -      agent-app-leak
23    27    27  0.6  3888 S    -      agent-app-leak
23    28    28  2.0 29388 SN   -      agent-app-leak
24    27    27  0.6  3888 S    -      agent-app-leak
24    28    28  1.9 29388 SN   -      agent-app-leak
25    27    27  0.5  3888 S    -      agent-app-leak
25    28    28  1.8 29388 SN   -      agent-app-leak
…
process exited at sample 26
2026-12-10 12:33:02,156 [INFO] [CpuWorker] Current Load: 5.00%
2026-12-10 12:33:05,272 [INFO] [CpuWorker] Current Load: 12.37%
2026-12-10 12:33:08,383 [INFO] [CpuWorker] Current Load: 21.46%
2026-12-10 12:33:11,499 [INFO] [CpuWorker] Current Load: 29.69%
2026-12-10 12:33:14,610 [INFO] [CpuWorker] Current Load: 36.69%
2026-12-10 12:33:17,722 [INFO] [CpuWorker] Current Load: 40.56%
2026-12-10 12:33:20,837 [INFO] [CpuWorker] Current Load: 46.58%
2026-12-10 12:33:23,946 [INFO] [CpuWorker] Current Load: 47.37%
2026-12-10 12:33:27,073 [INFO] [CpuWorker] Current Load: 56.06%
2026-12-10 12:33:27,182 [CRITICAL] [CpuWorker] CPU Threshold Violated! (56.059999999999995%).
```

## CPU 상한 10%, 스레드 비활성

```text
MEMORY_LIMIT=512 CPU_MAX_OCCUPY=10 MULTI_THREAD_ENABLE=false sampling=36s
sec pid tid cpu_percent rss_KiB state wait_channel executable
1    27    27 15.6  3888 S    -      agent-app-leak
1    28    28 28.2 29248 SN   -      agent-app-leak
2    27    27  7.3  3888 S    -      agent-app-leak
2    28    28 12.0 29248 SN   -      agent-app-leak
…
35    28    37  1.9 336764 SNl -      agent-app-leak
35    28    39  0.2 336764 SNl -      agent-app-leak
36    27    27  0.4  3888 S    -      agent-app-leak
36    28    28  0.7 336764 SNl -      agent-app-leak
36    28    37  1.8 336764 SNl -      agent-app-leak
36    28    39  0.2 336764 SNl -      agent-app-leak
27 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
28 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
…
process still present at observation deadline
2026-12-10 12:33:03,052 [INFO] [MemoryWorker] Current Heap: 25MB
2026-12-10 12:33:03,054 [INFO] [CpuWorker] Current Load: 5.00%
2026-12-10 12:33:06,095 [INFO] [MemoryWorker] Current Heap: 50MB
2026-12-10 12:33:06,168 [INFO] [CpuWorker] Current Load: 6.26%
2026-12-10 12:33:08,280 [INFO] [CpuWorker] Peak reached (10.00%). Starting cooldown...
2026-12-10 12:33:09,120 [INFO] [MemoryWorker] Current Heap: 75MB
2026-12-10 12:33:09,287 [INFO] [CpuWorker] Current Load: 10.00%
2026-12-10 12:33:12,145 [INFO] [MemoryWorker] Current Heap: 100MB
2026-12-10 12:33:12,394 [INFO] [CpuWorker] Current Load: 5.00%
2026-12-10 12:33:15,185 [INFO] [MemoryWorker] Current Heap: 125MB
2026-12-10 12:33:15,511 [INFO] [CpuWorker] Current Load: 6.61%
2026-12-10 12:33:17,623 [INFO] [CpuWorker] Peak reached (10.00%). Starting cooldown...
2026-12-10 12:33:18,214 [INFO] [MemoryWorker] Current Heap: 150MB
2026-12-10 12:33:18,626 [INFO] [CpuWorker] Current Load: 10.00%
2026-12-10 12:33:21,243 [INFO] [MemoryWorker] Current Heap: 175MB
2026-12-10 12:33:21,736 [INFO] [CpuWorker] Current Load: 5.28%
2026-12-10 12:33:24,347 [INFO] [MemoryWorker] Current Heap: 200MB
2026-12-10 12:33:24,849 [INFO] [CpuWorker] Current Load: 5.00%
2026-12-10 12:33:27,536 [INFO] [MemoryWorker] Current Heap: 225MB
2026-12-10 12:33:27,962 [INFO] [CpuWorker] Current Load: 6.63%
2026-12-10 12:33:30,562 [INFO] [MemoryWorker] Current Heap: 250MB
2026-12-10 12:33:31,071 [INFO] [CpuWorker] Current Load: 7.89%
2026-12-10 12:33:33,177 [INFO] [CpuWorker] Peak reached (10.00%). Starting cooldown...
2026-12-10 12:33:33,629 [INFO] [MemoryWorker] Current Heap: 275MB
2026-12-10 12:33:34,181 [INFO] [CpuWorker] Current Load: 10.00%
```

## CPU 상한 10%, 스레드 활성

```text
MEMORY_LIMIT=512 CPU_MAX_OCCUPY=10 MULTI_THREAD_ENABLE=true sampling=36s
sec pid tid cpu_percent rss_KiB state wait_channel executable
1    27    27 15.5  3880 S    -      agent-app-leak
1    28    28 27.9 29248 SN   -      agent-app-leak
2    27    27  7.3  3880 S    -      agent-app-leak
2    28    28 12.0 29248 SN   -      agent-app-leak
…
35    28    47  0.0 29184 SNl  -      agent-app-leak
35    28    48  0.0 29184 SNl  -      agent-app-leak
36    27    27  0.4  3880 S    -      agent-app-leak
36    28    28  0.6 29184 SNl  -      agent-app-leak
36    28    47  0.0 29184 SNl  -      agent-app-leak
36    28    48  0.0 29184 SNl  -      agent-app-leak
27 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
28 agent-app-leak  /run/rosetta/rosetta /home/agent-admin/agent-app/agent-app-leak /home/agent-admin/agent-app/agent-app-leak
…
process still present at observation deadline
>>> SYSTEM WARNING: POTENTIAL DEADLOCK IN CONCURRENT MODE.
2026-12-10 12:33:07,168 [INFO] [AgentWorker][Worker-Thread-1] LOCK ACQUIRED: [Shared_Memory_A]. (Holding...)
2026-12-10 12:33:07,169 [INFO] [AgentWorker][Worker-Thread-2] LOCK ACQUIRED: [Socket_Pool_B]. (Holding...)
2026-12-10 12:33:09,175 [INFO] [AgentWorker][Worker-Thread-2] WAITING for [Shared_Memory_A]... (Status: BLOCKED)
2026-12-10 12:33:09,175 [INFO] [AgentWorker][Worker-Thread-1] WAITING for [Socket_Pool_B]... (Status: BLOCKED)
```
