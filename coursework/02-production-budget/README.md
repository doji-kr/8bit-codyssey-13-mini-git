# 02 · 8bit 제작비 장부

Python 3.10 이상의 표준 라이브러리를 사용한다. 저장 위치는 기본 `./data/production-budget`이며 `-data-dir`로 바꿀 수 있다. 이 폴더 아래 JSONL 파일 세 개에 거래·카테고리·예산을 보존한다. 파일 재작성은 임시 파일을 완성한 뒤 교체한다.

```sh
python3 coursework/02-production-budget/main.py -help
python3 coursework/02-production-budget/main.py add
python3 coursework/02-production-budget/main.py list -limit 10
python3 coursework/02-production-budget/main.py search -type expense -category cloud
python3 coursework/02-production-budget/main.py budget set -month 2026-12 -amount 40000
python3 coursework/02-production-budget/main.py summary -month 2026-12 -top 3
python3 coursework/02-production-budget/main.py update -id ID -memo "8bit evaluation server"
python3 coursework/02-production-budget/main.py delete -id ID
python3 coursework/02-production-budget/main.py category add printing
python3 coursework/02-production-budget/main.py export -month 2026-12 -out production.csv
python3 coursework/02-production-budget/main.py import -from production.csv
```

`add`는 대화형이며 `update`는 옵션으로 지정한 필드만 수정한다. 기본 카테고리는 서버·에셋·도구·수입을 담는 `cloud`, `assets`, `tools`, `sales`다. 사용 중인 카테고리는 거래를 수정한 후 삭제할 수 있다. 거래 조회는 저장 파일 순서대로 최신순 스트리밍한다.

가져오기와 내보내기는 UTF-8 CSV 헤더 `date,type,category,amount,memo,tags`를 사용한다. 날짜는 `YYYY-MM-DD`, 타입은 `income` 또는 `expense`, 금액은 양의 정수다. 메모와 태그는 선택이며 여러 태그는 쉼표로 구분한다.
