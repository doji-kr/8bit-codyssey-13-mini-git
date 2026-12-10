"""Track 8bit production income, expenses, and budgets."""

import argparse
import csv
import sys
from collections import Counter
from dataclasses import asdict
from datetime import date
from functools import wraps
from itertools import islice
from pathlib import Path

from models import Transaction, positive, validate_month
from storage import Repository, atomic_writer


FIELDS = ("date", "type", "category", "amount", "memo", "tags")


def handle_errors(function):
    @wraps(function)
    def run(*args, **kwargs):
        try:
            function(*args, **kwargs)
        except (OSError, EOFError, ValueError, KeyboardInterrupt, csv.Error) as error:
            print(f"처리할 수 없습니다. {error or '입력 또는 파일 권한을 확인해 주세요.'}", file=sys.stderr)
            return 1
        return 0
    return run


def selected(transactions, args):
    month = getattr(args, "month", None)
    if month:
        validate_month(month)
    for key in ("start", "end"):
        boundary = getattr(args, key, None)
        if boundary and date.fromisoformat(boundary).isoformat() != boundary:
            raise ValueError("검색 기간은 YYYY-MM-DD 형식으로 입력해 주세요.")
    if getattr(args, "start", None) and getattr(args, "end", None) and args.start > args.end:
        raise ValueError("검색 시작일은 종료일과 같거나 빨라야 합니다.")
    for row in transactions:
        if month and not row.date.startswith(month):
            continue
        if getattr(args, "start", None) and row.date < args.start:
            continue
        if getattr(args, "end", None) and row.date > args.end:
            continue
        if getattr(args, "category", None) and row.category != args.category:
            continue
        if getattr(args, "type", None) and row.type != args.type:
            continue
        if getattr(args, "q", None) and args.q.casefold() not in row.memo.casefold():
            continue
        if getattr(args, "tag", None) and args.tag not in row.tags.split(","):
            continue
        yield row


def show(rows):
    count = 0
    for row in rows:
        print(row.id, row.date, row.type, row.category, row.amount, row.memo, row.tags, sep="\t")
        count += 1
    if not count:
        print("데이터 없음")


def fields(parser):
    for field in FIELDS:
        parser.add_argument(f"-{field}", f"--{field}")


def filters(parser, month=False):
    parser.add_argument("-from", "--from", dest="start")
    parser.add_argument("-to", "--to", dest="end")
    if month:
        parser.add_argument("-month", "--month")
    else:
        for arg in ("category", "type", "q", "tag"):
            parser.add_argument(f"-{arg}", f"--{arg}")


def parser():
    root = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    root.add_argument("-help", action="help")
    root.add_argument("-data-dir", "--data-dir", default="./data/production-budget")
    subs = root.add_subparsers(dest="command", required=True)

    def add(name, parents=subs):
        command = parents.add_parser(name, allow_abbrev=False)
        command.add_argument("-help", action="help")
        return command

    add("add")
    add("list").add_argument("-limit", "--limit", type=positive, default=20)
    filters(add("search"))
    add("delete").add_argument("-id", "--id", required=True)
    update = add("update")
    update.add_argument("-id", "--id", required=True)
    fields(update)
    summary = add("summary")
    summary.add_argument("-month", "--month", required=True)
    summary.add_argument("-top", "--top", type=positive, default=5)
    budget = add("budget").add_subparsers(dest="action", required=True)
    budget_set = add("set", budget)
    budget_set.add_argument("-month", "--month", required=True)
    budget_set.add_argument("-amount", "--amount", type=positive, required=True)
    add("list", budget)
    cats = add("category").add_subparsers(dest="action", required=True)
    add("add", cats).add_argument("name")
    add("remove", cats).add_argument("name")
    add("list", cats)
    add("import").add_argument("-from", "--from", dest="source", required=True, type=Path)
    export = add("export")
    filters(export, month=True)
    export.add_argument("-out", "--out", required=True, type=Path)
    return root


def do_category(repo, args):
    cats = repo.categories()
    if args.action == "list":
        print("\n".join(sorted(cats)) or "데이터 없음")
        return
    name = args.name.strip()
    if not name:
        raise ValueError("카테고리 이름이 필요합니다.")
    if args.action == "add":
        if name in cats:
            raise ValueError("이미 등록된 카테고리입니다.")
        cats.add(name)
    else:
        if name not in cats:
            raise ValueError("없는 카테고리입니다.")
        if any(row.category == name for row in repo.transactions()):
            raise ValueError("거래에서 사용 중인 카테고리입니다. 거래를 먼저 수정해 주세요.")
        cats.remove(name)
    repo.write("categories", sorted(cats))
    print("저장 완료")


def summary(repo, args):
    income = expense = seen = 0
    totals = Counter()
    for row in selected(repo.transactions(), args):
        seen += 1
        if row.type == "income":
            income += row.amount
        else:
            expense += row.amount
            totals[row.category] += row.amount
    if not seen:
        print("데이터 없음")
    print(f"수입 {income} · 지출 {expense} · 잔액 {income - expense}")
    for category, amount in totals.most_common(args.top):
        print(f"{category}: {amount}")
    budget = repo.budgets().get(args.month)
    if budget is not None:
        warning = " · 예산 초과" if expense > budget else ""
        print(f"예산 {budget} · 사용률 {expense / budget:.1%}{warning}")


def exchange(repo, args):
    if args.command == "import":
        with args.source.open(encoding="utf-8-sig", newline="") as handle:
            rows = csv.DictReader(handle)
            required = set(FIELDS[:4])
            if not required.issubset(rows.fieldnames or ()):
                raise ValueError("CSV에 date, type, category, amount 열이 필요합니다.")
            cats = repo.categories()
            additions = [Transaction.validated(row, cats) for row in rows]
        repo.replace_transactions(additions)
        print(f"{len(additions)}건 가져오기 완료")
        return
    if not args.month and not (args.start and args.end):
        raise ValueError("-month 또는 -from과 -to를 모두 지정해 주세요.")
    if args.out.resolve().parent == repo.root.resolve() and (
        args.out.name in ("transactions.jsonl", "categories.jsonl", "budgets.jsonl", ".lock")
    ):
        raise ValueError("기록 저장소가 아닌 CSV 출력 경로를 지정해 주세요.")
    count = 0
    with atomic_writer(args.out) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in selected(repo.transactions(), args):
            writer.writerow(asdict(row))
            count += 1
    print(f"{count}건 내보내기 완료")


def dispatch(repo, args):
    if args.command == "add":
        fields = {key: input(f"{key}: ").strip() for key in FIELDS}
        item = Transaction.validated(fields, repo.categories())
        repo.replace_transactions([item])
        print(f"저장 완료 {item.id}")
    elif args.command in ("delete", "update"):
        item = next((row for row in repo.transactions() if row.id == args.id), None)
        if not item:
            raise ValueError("없는 데이터입니다. list에서 ID를 확인해 주세요.")
        updated = []
        if args.command == "update":
            values = {field: getattr(args, field) for field in FIELDS if getattr(args, field) is not None}
            if not values:
                raise ValueError("수정할 필드를 한 개 이상 지정해 주세요.")
            updated = [Transaction.validated(asdict(item) | values, repo.categories(), ident=item.id)]
        repo.replace_transactions(updated, removed=item.id)
        print(f"저장 완료 {item.id}")
    elif args.command == "list":
        show(islice(repo.transactions(), args.limit))
    elif args.command == "search":
        show(selected(repo.transactions(), args))
    elif args.command == "summary":
        summary(repo, args)
    elif args.command == "budget":
        budgets = repo.budgets()
        if args.action == "list":
            print("\n".join(f"{month}: {amount}" for month, amount in sorted(budgets.items())) or "데이터 없음")
        else:
            budgets[validate_month(args.month)] = args.amount
            repo.write("budgets", ({"month": month, "amount": amount} for month, amount in sorted(budgets.items())))
            print("예산 저장 완료")
    elif args.command == "category":
        do_category(repo, args)
    else:
        exchange(repo, args)


@handle_errors
def main(argv=None):
    args = parser().parse_args(argv)
    repo = Repository(args.data_dir)
    with repo.locked():
        repo.initialize()
        dispatch(repo, args)


if __name__ == "__main__":
    raise SystemExit(main())
