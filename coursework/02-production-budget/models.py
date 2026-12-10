from dataclasses import dataclass
from datetime import date
from uuid import uuid4


@dataclass(frozen=True)
class Transaction:
    id: str
    date: str
    type: str
    category: str
    amount: int
    memo: str = ""
    tags: str = ""

    @classmethod
    def validated(cls, values, categories, *, ident=None):
        when = values["date"]
        if date.fromisoformat(when).isoformat() != when:
            raise ValueError("날짜는 YYYY-MM-DD 형식이어야 합니다.")
        kind = values["type"]
        if kind not in ("income", "expense"):
            raise ValueError("타입을 income 또는 expense로 입력해 주세요.")
        group = values["category"]
        if group not in categories:
            raise ValueError(f"'{group}'을(를) category add로 먼저 등록해 주세요.")
        amount = positive(values["amount"])
        tags = ",".join(tag.strip() for tag in (values.get("tags") or "").split(",") if tag.strip())
        return cls(ident or uuid4().hex, when, kind, group, amount, values.get("memo") or "", tags)


def positive(value):
    amount = int(value)
    if amount <= 0:
        raise ValueError("금액과 개수는 양의 정수로 입력해 주세요.")
    return amount


def validate_month(month):
    full = f"{month}-01"
    if date.fromisoformat(full).isoformat() != full:
        raise ValueError("월은 YYYY-MM 형식으로 입력해 주세요.")
    return month
