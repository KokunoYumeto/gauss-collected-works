"""Independent exact finite checks for the two bounded native383 entries."""
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json

from c3_records import OUT

CASE = OUT / "knowledge/CHEATSHEET/cases/G027"


def add(a, b):
    c = dict(a)
    for k, v in b.items():
        c[k] = c.get(k, Fraction(0)) + v
        if c[k] == 0:
            del c[k]
    return c


def mul(a, b):
    c = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            c[k] = c.get(k, Fraction(0)) + va * vb
    return {k: v for k, v in c.items() if v}


def scale(a, n):
    return {k: n * v for k, v in a.items() if n * v}


def sub(a, b):
    return add(a, scale(b, -1))


def evaluate(poly, values):
    total = Fraction(0)
    for powers, coefficient in poly.items():
        term = coefficient
        for value, power in zip(values, powers):
            term *= value ** power
        total += term
    return total


def poly_json(poly):
    return [{"powers of U,V,W,Z": list(k), "coefficient": str(v)} for k, v in sorted(poly.items())]


def exact_decimal(q):
    with localcontext() as ctx:
        ctx.prec = 100
        return str(Decimal(q.numerator) / Decimal(q.denominator))


def main():
    U, V, W, Z = [{tuple(int(i == j) for i in range(4)): Fraction(1)} for j in range(4)]
    one = {(0, 0, 0, 0): Fraction(1)}
    d = sub(U, V)
    r1 = sub(scale(W, 2), add(U, V))
    r2 = sub(mul(Z, Z), mul(U, V))
    F = sub(scale(sub(mul(W, W), mul(Z, Z)), 16), scale(d, 4))
    decomposition = add(scale(mul(d, sub(d, one)), 4),
                        sub(scale(mul(r1, add(scale(W, 2), add(U, V))), 4), scale(r2, 16)))
    difference = sub(F, decomposition)
    assert difference == {}
    with localcontext() as ctx:
        ctx.prec = 100
        a = Decimal(2).sqrt()
        b = Decimal(1)
        values = [(a, b)]
        for _ in range(4):
            a, b = (a + b) / 2, (a * b).sqrt()
            values.append((a, b))
        a3, b3 = values[3]
        a4, b4 = values[4]
        decimal_d = a3 - b3
        decimal_L = 16 * (a4 * a4 - b4 * b4)
        decimal_P = 4 * decimal_d
        approximations = {"a3": str(a3), "b3": str(b3), "d": str(decimal_d),
                          "left member": str(decimal_L), "printed middle member": str(decimal_P),
                          "left minus printed middle": str(decimal_L - decimal_P)}
    X = Fraction("7.9868500")
    Y = Fraction("4.395207")
    H = sub(sub(mul(U, U), mul(V, V)), scale(one, 59))
    residual = evaluate(H, [X, Y, Fraction(0), Fraction(0)])
    assert residual == Fraction(-14528071650349, 10**12)
    box_x = [X - Fraction(1, 2 * 10**7), X + Fraction(1, 2 * 10**7)]
    box_y = [Y - Fraction(1, 2 * 10**6), Y + Fraction(1, 2 * 10**6)]
    interval = [box_x[0]**2 - box_y[1]**2, box_x[1]**2 - box_y[0]**2]
    assert interval[1] < 59
    images = [
        "G025/III383-article10-first-table.png",
        "G025/III383-article10-second-table-left.png",
        "G025/III383-article10-second-table-right.png",
        "G027/III383-article9-identities-left.png",
        "G027/III383-article9-identities-right.png",
        "G027/III383-article10-initial-values.png",
        "G027/III370-iii_figures-recurrence-left.png",
        "G027/III370-iii_figures-recurrence-right.png",
    ]
    receipt = {
        "place": "A0004", "case": "G027", "worker": "iii_figures",
        "actually opened images": [{"file": name, "SHA-256": hashlib.sha256((CASE.parent / name).read_bytes()).hexdigest()} for name in images],
        "native reading": {
            "first table": r"Fourth middle member is \(4(x^{\prime\prime\prime}-y^{\prime\prime\prime})\), with no raised square after the closing parenthesis.",
            "second table": r"First right member is \(xx-y^{\prime}y^{\prime}=59\); \(x=7.9868500\) and \(y^{\prime}=4.395207\) are visible in the paired left crop.",
            "same-page context": r"The two difference identities have the printed squared differences and factor \(\tfrac14\). The first example explicitly sets \(x=\sqrt2,\ y=1\).",
            "recurrence context": "Native370 gives successive arithmetic and geometric means, with positive real inputs and positive square-root values.",
        },
        "finite algebraic evaluation": {
            "domain": r"\(\mathbb Q[U,V,W,Z]\)", "codomain": r"The real algebraic field \(\overline{\mathbb Q}\cap\mathbb R\).",
            "generator assignment": r"\(U\mapsto a_3,\ V\mapsto b_3,\ W\mapsto a_4,\ Z\mapsto b_4\), where \(a_0=\sqrt2,\ b_0=1\). The four explicit evaluations use \(a_{j+1}=(a_j+b_j)/2\) and \(b_{j+1}=\sqrt{a_jb_j}>0\) for the finite index set \(j=0,1,2,3\).",
            "map on a polynomial": r"\(\sum c_{ijkl}U^iV^jW^kZ^l\mapsto\sum c_{ijkl}a_3^i b_3^j a_4^k b_4^l\). Finite coefficient addition and convolution give preservation of addition, multiplication and \(1\).",
            "F": r"\(16(W^2-Z^2)-4(U-V)\)", "F coefficients": poly_json(F),
            "exact coefficient identity": r"\(F=4(U-V)(U-V-1)+4(2W-U-V)(2W+U+V)-16(Z^2-UV)\)",
            "coefficient difference": poly_json(difference),
            "vanishing relation images": [r"\(2a_4-a_3-b_3=0\)", r"\(b_4^2-a_3b_3=0\)"],
            "finite sign argument": r"At the three explicitly constructed pairs \(j=1,2,3\), expansion gives \(a_j^2-b_j^2=(a_{j-1}-b_{j-1})^2/4>0\). The finite average/root evaluations give \(1<b_j<a_j<\sqrt2<3/2\). Hence \(0<a_3-b_3<1/2\), and the image of \(F\) is \(4(a_3-b_3)(a_3-b_3-1)<0\).",
            "decimal diagnostics only": approximations,
        },
        "literal-decimal evaluation": {
            "map": r"\(\mathbb Q[X,Y]\to\mathbb Q\), with \(X\mapsto159737/20000\) and \(Y\mapsto4395207/1000000\). Monomials map multiplicatively and rational coefficients remain fixed.",
            "X": str(X), "Y": str(Y), "X^2-Y^2": str(X*X-Y*Y),
            "exact decimal X^2-Y^2": exact_decimal(X*X-Y*Y),
            "residual from59": str(residual), "exact decimal residual": exact_decimal(residual),
            "explicit closed box X": [str(q) for q in box_x], "explicit closed box Y": [str(q) for q in box_y],
            "box image endpoints for X^2-Y^2": [str(q) for q in interval],
            "box image decimal endpoints": [exact_decimal(q) for q in interval],
            "box upper endpoint less than59": True,
        },
        "editorial action": "Retain all printed formulas. This receipt adds no general repair theorem and changes no edition text. Findings are sent to root before a source-slip row is written.",
    }
    (CASE / "independent_iii_figures.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print({"exact polynomial coefficient difference": difference,
           "first equality decimal diagnostics": approximations,
           "second printed-member evaluation": exact_decimal(X*X-Y*Y),
           "second residual": exact_decimal(residual),
           "explicit box endpoints": [exact_decimal(q) for q in interval],
           "actually opened images": len(images)})


if __name__ == "__main__":
    main()
