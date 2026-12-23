"""具名 Lambda Calculus 解譯器：正常序、逐步 beta 化簡及 alpha 改名。"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re


# 1. 抽象語法樹（AST）：變數、函數抽象、函數應用。
@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Abs:
    param: str
    body: Term


@dataclass(frozen=True)
class App:
    func: Term
    arg: Term


Term = Var | Abs | App


def show(term: Term) -> str:
    """使用完整括號顯示語法樹，避免結合順序不清楚。"""
    if isinstance(term, Var):
        return term.name
    if isinstance(term, Abs):
        return f"(λ{term.param}.{show(term.body)})"
    return f"({show(term.func)} {show(term.arg)})"


# 2. 詞法與遞迴下降語法分析。
TOKEN = re.compile(r"\\|λ|[A-Za-z_][A-Za-z0-9_]*|[().]|\s+")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def tokenize(source: str) -> list[str]:
    tokens = []
    pos = 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        if match is None:
            raise ValueError(f"無效字元：{source[pos]!r}（位置 {pos + 1}）")
        token = match.group()
        if not token.isspace():
            tokens.append(token)
        pos = match.end()
    return tokens


class Parser:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self, expected: str | None = None) -> str:
        token = self.peek()
        if token is None:
            raise ValueError("算式意外結束")
        if expected is not None and token != expected:
            raise ValueError(f"預期 {expected!r}，但讀到 {token!r}")
        self.pos += 1
        return token

    @staticmethod
    def is_name(token: str | None) -> bool:
        return token is not None and IDENT.fullmatch(token) is not None

    def term(self) -> Term:
        if self.peek() in ("λ", "\\"):
            self.take()
            params = []
            while self.is_name(self.peek()):
                params.append(self.take())
            if not params:
                raise ValueError("λ 後面必須有參數名稱")
            self.take(".")
            body = self.term()
            # λx y.body 等同 λx.λy.body。
            for name in reversed(params):
                body = Abs(name, body)
            return body

        result = self.atom()
        # f x y 等同 (f x) y：應用採左結合。
        while self.peek() == "(" or self.is_name(self.peek()):
            result = App(result, self.atom())
        return result

    def atom(self) -> Term:
        token = self.peek()
        if token == "(":
            self.take("(")
            term = self.term()
            self.take(")")
            return term
        if self.is_name(token):
            return Var(self.take())
        raise ValueError(f"預期變數或括號，卻讀到 {token!r}")


def parse(source: str) -> Term:
    parser = Parser(tokenize(source))
    result = parser.term()
    if parser.peek() is not None:
        raise ValueError(f"未預期的 token：{parser.peek()!r}")
    return result


# 3. 自由變數與避免變數捕獲的替換。
def free_vars(term: Term) -> set[str]:
    if isinstance(term, Var):
        return {term.name}
    if isinstance(term, Abs):
        return free_vars(term.body) - {term.param}
    return free_vars(term.func) | free_vars(term.arg)


def all_names(term: Term) -> set[str]:
    if isinstance(term, Var):
        return {term.name}
    if isinstance(term, Abs):
        return {term.param} | all_names(term.body)
    return all_names(term.func) | all_names(term.arg)


def fresh_name(base: str, forbidden: set[str]) -> str:
    i = 1
    while f"{base}_{i}" in forbidden:
        i += 1
    return f"{base}_{i}"


def rename_bound(body: Term, old: str, new: str) -> Term:
    """僅改名由外層指定參數所綁定的出現；同名內層 λ 會遮蔽它。"""
    if isinstance(body, Var):
        return Var(new) if body.name == old else body
    if isinstance(body, Abs):
        if body.param == old:
            return body
        return Abs(body.param, rename_bound(body.body, old, new))
    return App(rename_bound(body.func, old, new),
               rename_bound(body.arg, old, new))


def substitute(term: Term, var: str, value: Term,
               notes: list[str]) -> Term:
    """term[var := value]，只替換自由出現的 var。"""
    if isinstance(term, Var):
        return value if term.name == var else term
    if isinstance(term, App):
        return App(substitute(term.func, var, value, notes),
                   substitute(term.arg, var, value, notes))

    name, body = term.param, term.body
    if name == var or var not in free_vars(body):
        return term

    # 若替換值的自由變數可能被 λ 捕獲，先 alpha conversion。
    if name in free_vars(value):
        new_name = fresh_name(name, all_names(body) | all_names(value) | {var, name})
        renamed = Abs(new_name, rename_bound(body, name, new_name))
        notes.append(f"α: {show(term)} → {show(renamed)}")
        name, body = renamed.param, renamed.body
    return Abs(name, substitute(body, var, value, notes))


# 4. 正常序（左側最外層優先）每次只執行一個 beta reduction。
@dataclass(frozen=True)
class Step:
    result: Term
    redex: Term
    alpha_notes: tuple[str, ...]


def reduce_once(term: Term) -> Step | None:
    if isinstance(term, App):
        if isinstance(term.func, Abs):
            notes: list[str] = []
            result = substitute(term.func.body, term.func.param, term.arg, notes)
            return Step(result, term, tuple(notes))

        left = reduce_once(term.func)
        if left is not None:
            return Step(App(left.result, term.arg), left.redex, left.alpha_notes)
        right = reduce_once(term.arg)
        if right is not None:
            return Step(App(term.func, right.result), right.redex, right.alpha_notes)

    elif isinstance(term, Abs):
        inner = reduce_once(term.body)
        if inner is not None:
            return Step(Abs(term.param, inner.result),
                        inner.redex, inner.alpha_notes)

    return None


def has_redex(term: Term) -> bool:
    if isinstance(term, App):
        return (isinstance(term.func, Abs) or has_redex(term.func)
                or has_redex(term.arg))
    if isinstance(term, Abs):
        return has_redex(term.body)
    return False


def evaluate(source: str, max_steps: int = 100, trace: bool = True
             ) -> tuple[Term, int, bool]:
    """回傳 (最後算式, beta 步數, 是否為正常形)，可逐步顯示。"""
    if max_steps < 0:
        raise ValueError("步數上限不得為負")
    term = parse(source)
    steps = 0
    if trace:
        print(f"Step 0: {show(term)}")

    while steps < max_steps:
        step = reduce_once(term)
        if step is None:
            break
        steps += 1
        if trace:
            print(f"  Redex: {show(step.redex)}")
            for note in step.alpha_notes:
                print(f"  {note}")
            print(f"Step {steps} [β]: {show(step.result)}")
        term = step.result

    normal = not has_redex(term)
    if trace:
        print(f"Result: {show(term)}")
        print(f"Beta steps: {steps}")
        print("Status: normal form" if normal
              else "Status: step limit reached (not a normal form)")
    return term, steps, normal


# 5. 支援單一算式或多筆測試程式。
def main() -> None:
    cli = argparse.ArgumentParser(description="Lambda Calculus interpreter")
    inputs = cli.add_mutually_exclusive_group()
    inputs.add_argument("--expr", help="單一 Lambda 算式")
    inputs.add_argument("--file", type=Path,
                        help="文字檔，每行一個算式，# 開頭為註解")
    cli.add_argument("--max-steps", type=int, default=100)
    args = cli.parse_args()

    if args.max_steps < 0:
        cli.error("--max-steps must be non-negative")
    try:
        if args.expr is not None:
            evaluate(args.expr, args.max_steps)
        else:
            path = args.file or Path(__file__).with_name("examples.txt")
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("#"):
                    print(f"\n=== {line[1:].strip()} ===")
                else:
                    print(f"Input: {line}")
                    evaluate(line, args.max_steps)
    except (ValueError, OSError, RecursionError) as exc:
        cli.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
