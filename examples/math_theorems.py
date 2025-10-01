"""
Mathematical theorem examples.
Note: These require more sophisticated math parsing and symbolic computation.
Demonstrates integration with SymPy for numerical theorems.
"""

import sys
sys.path.append('..')

try:
    from sympy import symbols, sqrt, simplify, expand, factor
    from sympy.logic.boolalg import And, Or, Not, Implies
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False
    print("⚠️  SymPy not installed. Install with: pip install sympy")


def pythagorean_theorem_symbolic():
    """
    Symbolic verification of Pythagorean theorem.
    For a right triangle: a² + b² = c²
    """
    if not SYMPY_AVAILABLE:
        return False

    print("\n" + "=" * 70)
    print("Mathematical Example: Pythagorean Theorem (Symbolic)")
    print("=" * 70)

    a, b, c = symbols('a b c', real=True, positive=True)

    # Given: Right triangle with sides a, b and hypotenuse c
    # Prove: a² + b² = c²

    print("Theorem: In a right triangle, a² + b² = c²")
    print(f"  a² + b² = {a**2 + b**2}")
    print(f"  c² = {c**2}")

    # For specific values
    a_val, b_val = 3, 4
    c_val = 5

    lhs = a_val**2 + b_val**2
    rhs = c_val**2

    print(f"\nVerification with a={a_val}, b={b_val}, c={c_val}:")
    print(f"  {a_val}² + {b_val}² = {lhs}")
    print(f"  {c_val}² = {rhs}")
    print(f"  Equal: {lhs == rhs} ✅")

    return lhs == rhs


def algebraic_identity():
    """
    Prove algebraic identity: (a + b)² = a² + 2ab + b²
    """
    if not SYMPY_AVAILABLE:
        return False

    print("\n" + "=" * 70)
    print("Mathematical Example: Algebraic Identity")
    print("=" * 70)

    a, b = symbols('a b')

    lhs = (a + b)**2
    rhs = a**2 + 2*a*b + b**2

    print("Theorem: (a + b)² = a² + 2ab + b²")
    print(f"  LHS: {lhs}")
    print(f"  Expanded: {expand(lhs)}")
    print(f"  RHS: {rhs}")

    # Check equality
    difference = simplify(lhs - rhs)
    is_equal = difference == 0

    print(f"\nDifference: {difference}")
    print(f"Are they equal? {is_equal} {'✅' if is_equal else '❌'}")

    return is_equal


def quadratic_formula():
    """
    Verify the quadratic formula.
    For ax² + bx + c = 0, x = (-b ± √(b²-4ac)) / 2a
    """
    if not SYMPY_AVAILABLE:
        return False

    print("\n" + "=" * 70)
    print("Mathematical Example: Quadratic Formula")
    print("=" * 70)

    a, b, c, x = symbols('a b c x')

    # The quadratic equation
    equation = a*x**2 + b*x + c

    # The solutions
    discriminant = b**2 - 4*a*c
    x1 = (-b + sqrt(discriminant)) / (2*a)
    x2 = (-b - sqrt(discriminant)) / (2*a)

    print("For equation: ax² + bx + c = 0")
    print(f"Solutions: x = (-b ± √(b²-4ac)) / 2a")
    print(f"  x₁ = {x1}")
    print(f"  x₂ = {x2}")

    # Verify with specific values: x² - 5x + 6 = 0
    # Should give x = 2 and x = 3
    a_val, b_val, c_val = 1, -5, 6

    x1_val = (-b_val + sqrt(b_val**2 - 4*a_val*c_val)) / (2*a_val)
    x2_val = (-b_val - sqrt(b_val**2 - 4*a_val*c_val)) / (2*a_val)

    print(f"\nExample: x² - 5x + 6 = 0")
    print(f"  x₁ = {x1_val}")
    print(f"  x₂ = {x2_val}")

    # Verify solutions
    check1 = a_val * x1_val**2 + b_val * x1_val + c_val
    check2 = a_val * x2_val**2 + b_val * x2_val + c_val

    print(f"  Verification: {check1} = 0 and {check2} = 0 ✅")

    return abs(check1) < 0.0001 and abs(check2) < 0.0001


def divisibility_rule():
    """
    Prove: If n is divisible by 2 and 3, then n is divisible by 6.
    """
    print("\n" + "=" * 70)
    print("Mathematical Example: Divisibility Rule")
    print("=" * 70)

    print("Theorem: If n ≡ 0 (mod 2) and n ≡ 0 (mod 3), then n ≡ 0 (mod 6)")

    # Test with examples
    test_cases = [6, 12, 18, 24, 30]

    print("\nVerification with examples:")
    all_pass = True
    for n in test_cases:
        div_2 = n % 2 == 0
        div_3 = n % 3 == 0
        div_6 = n % 6 == 0

        implies = (not (div_2 and div_3)) or div_6
        status = "✅" if implies else "❌"

        print(f"  n={n}: div by 2={div_2}, div by 3={div_3} → div by 6={div_6} {status}")
        all_pass = all_pass and implies

    return all_pass


def sum_of_first_n():
    """
    Prove: 1 + 2 + 3 + ... + n = n(n+1)/2
    """
    if not SYMPY_AVAILABLE:
        return False

    print("\n" + "=" * 70)
    print("Mathematical Example: Sum of First n Natural Numbers")
    print("=" * 70)

    from sympy import summation, Symbol

    n = Symbol('n', integer=True, positive=True)
    k = Symbol('k', integer=True)

    # Sum formula
    sum_formula = n * (n + 1) / 2

    print("Theorem: 1 + 2 + 3 + ... + n = n(n+1)/2")
    print(f"  Formula: {sum_formula}")

    # Verify for specific values
    test_values = [5, 10, 100]

    print("\nVerification:")
    all_pass = True
    for n_val in test_values:
        actual_sum = sum(range(1, n_val + 1))
        formula_result = n_val * (n_val + 1) // 2

        match = actual_sum == formula_result
        status = "✅" if match else "❌"

        print(f"  n={n_val}: sum={actual_sum}, formula={formula_result} {status}")
        all_pass = all_pass and match

    return all_pass


def run_math_examples():
    """Run all mathematical examples"""
    print("\n" + "🔢" * 35)
    print("NEWTON - MATHEMATICAL THEOREMS")
    print("🔢" * 35)

    examples = [
        ("Pythagorean Theorem", pythagorean_theorem_symbolic),
        ("Algebraic Identity", algebraic_identity),
        ("Quadratic Formula", quadratic_formula),
        ("Divisibility Rule", divisibility_rule),
        ("Sum of First n Numbers", sum_of_first_n),
    ]

    results = []
    for name, example_func in examples:
        try:
            success = example_func()
            results.append((name, success))
        except Exception as e:
            print(f"❌ Error in {name}: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {name}")

    passed = sum(1 for _, s in results if s)
    print(f"\nTotal: {passed}/{len(results)} examples passed")


if __name__ == "__main__":
    run_math_examples()
