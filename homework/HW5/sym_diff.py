"""習題二：以遞迴方式進行符號微分，不使用 SymPy。"""
import ast


def is_number(value):
    return type(value) in (int, float)


def simplify(op, a, b):
    """簡化常數及常見的 0、1 運算。"""
    if is_number(a) and is_number(b):
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/" and b != 0:
            return a / b
        if op == "**":
            return a ** b

    if op == "+":
        if a == 0:
            return b
        if b == 0:
            return a
    elif op == "-":
        if b == 0:
            return a
    elif op == "*":
        if a == 0 or b == 0:
            return 0
        if a == 1:
            return b
        if b == 1:
            return a
        # 合併相鄰的數值係數，例如 2 * (2 * x) -> 4 * x。
        if is_number(a) and isinstance(b, tuple) and len(b) == 3 and b[0] == "*" and is_number(b[1]):
            return simplify("*", a * b[1], b[2])
    elif op == "/":
        if a == 0 and b != 0:
            return 0
        if b == 1:
            return a
    elif op == "**":
        if b == 0:
            return 1
        if b == 1:
            return a
    return (op, a, b)


def parse_node(node):
    """將 Python 算式的 AST 遞迴轉換為 tuple 表達式樹。"""
    if isinstance(node, ast.Constant) and is_number(node.value):
        return node.value
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.UnaryOp):
        value = parse_node(node.operand)
        if isinstance(node.op, ast.USub):
            return simplify("*", -1, value)
        if isinstance(node.op, ast.UAdd):
            return value
    if isinstance(node, ast.BinOp):
        ops = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*",
               ast.Div: "/", ast.Pow: "**"}
        op = ops.get(type(node.op))
        if op is not None:
            return simplify(op, parse_node(node.left), parse_node(node.right))
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in ("sin", "cos", "exp", "log")
            and len(node.args) == 1 and not node.keywords):
        return (node.func.id, parse_node(node.args[0]))
    raise ValueError("不支援的算式")


def derivative(expr, var):
    """以遞迴方式依照運算子的微分規則計算。"""
    if is_number(expr):
        return 0
    if isinstance(expr, str):
        return 1 if expr == var else 0

    if not isinstance(expr, tuple) or not expr:
        raise ValueError("算式必須為數字、變數或 tuple")

    op = expr[0]
    if len(expr) == 2:
        u = expr[1]
        du = derivative(u, var)
        if op == "sin":
            return simplify("*", ("cos", u), du)
        if op == "cos":
            return simplify("*", simplify("*", -1, ("sin", u)), du)
        if op == "exp":
            return simplify("*", ("exp", u), du)
        if op == "log":
            return simplify("/", du, u)
        raise ValueError("不支援的一元運算")

    if len(expr) != 3:
        raise ValueError("二元運算必須有兩個運算元")
    u, v = expr[1], expr[2]
    du, dv = derivative(u, var), derivative(v, var)
    if op == "+" or op == "-":
        return simplify(op, du, dv)
    if op == "*":
        return simplify("+", simplify("*", du, v), simplify("*", u, dv))
    if op == "/":
        top = simplify("-", simplify("*", du, v), simplify("*", u, dv))
        return simplify("/", top, simplify("**", v, 2))
    if op in ("**", "^"):
        if is_number(v):
            if v == 0:
                return 0
            return simplify("*", simplify("*", v, simplify("**", u, v - 1)), du)
        # 一般次方公式適用於底數為正的實數範圍。
        terms = simplify("+", simplify("*", dv, ("log", u)),
                         simplify("*", v, simplify("/", du, u)))
        return simplify("*", simplify("**", u, v), terms)
    raise ValueError(f"不支援的運算子：{op}")


def sym_diff(expr, var="x"):
    """接受中綴算式字串或前綴 tuple；回傳符號表達式樹。"""
    if isinstance(expr, str):
        expr = parse_node(ast.parse(expr.replace("^", "**"), mode="eval").body)
    return derivative(expr, var)


def format_expr(expr):
    """將表達式樹轉換為易讀的算式。"""
    if not isinstance(expr, tuple):
        return str(expr)
    if len(expr) == 2:
        return f"{expr[0]}({format_expr(expr[1])})"
    op, u, v = expr
    return f"({format_expr(u)} {op} {format_expr(v)})"


if __name__ == "__main__":
    expr = "x**3 + 2*x**2 + 5*x + 7"
    print("f(x) =", expr)
    print("f'(x) =", format_expr(sym_diff(expr)))

    expr = "sin(x**2)"
    print("\nf(x) =", expr)
    print("f'(x) =", format_expr(sym_diff(expr)))
