# 06 · 8bit 변경 요약 도구

Python 3.10 이상의 표준 라이브러리를 사용한다. 8bit 저장소 루트에서 `AI_API_KEY`, `AI_MODEL`을 환경 변수로 설정한다. OpenAI 호환 주소는 `AI_API_BASE_URL`로 지정할 수 있다.

```sh
python3 coursework/06-git-summary/main.py commit
python3 coursework/06-git-summary/main.py pr -safe-mode -max-tokens 650
```

도구는 로컬 Git 변경 사항을 읽어 제목 또는 PR 본문 초안을 출력한다. 키·이메일 등의 패턴을 마스킹한다. `-safe-mode`는 diff를 최대 200줄로 줄인다. 모델로 전송할 변경 내용을 검토한 후 실행하고 Git에 올리는 작업은 초안을 검토한 사람이 한다.

아래 출력은 Spark의 로컬 모델에 시험용 매뉴얼 diff를 보낸 실제 결과다.

```text
--- Pull request ---
Add demo playback instruction to 8bit sample guide

## Why
- The manual.md file previously only contained a title heading with no usage instructions for the user.

## What
- A new line was added to manual.md: 'Press Enter to play the demo.'
- This provides the user with a simple instruction on how to interact with the 8bit sample demo.

## How to Test
- Suggested: Open manual.md and verify the new line 'Press Enter to play the demo.' is present below the heading.
- Suggested: Run the demo application and confirm that pressing Enter triggers demo playback as described.
- No tests were executed as part of this patch.
```
