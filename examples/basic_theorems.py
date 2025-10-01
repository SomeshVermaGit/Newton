"""
Example theorems demonstrating Newton's capabilities.
"""

import sys
sys.path.append('..')

from newton import Newton
from logic_engine import (
    Formula, Term, LogicOperator,
    create_formula, atomic_formula, create_term
)


def example_modus_ponens():
    """
    Demonstrate Modus Ponens inference.
    Given: P, P → Q
    Prove: Q
    """
    print("\n" + "=" * 70)
    print("Example 1: Modus Ponens")
    print("=" * 70)

    newton = Newton(use_llm=False)

    # Create propositions
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))

    # Add axioms
    newton.add_axiom(P, "P is true")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "If P then Q")

    # Prove Q
    proof = newton.prove(Q)

    return proof is not None


def example_hypothetical_syllogism():
    """
    Demonstrate chaining implications.
    Given: P → Q, Q → R
    Prove: P → R (through P, then derive R)
    """
    print("\n" + "=" * 70)
    print("Example 2: Hypothetical Syllogism")
    print("=" * 70)

    newton = Newton(use_llm=False)

    # Create propositions
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))
    R = atomic_formula(create_term("R"))

    # Add axioms
    newton.add_axiom(P, "P is true")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "P implies Q")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, Q, R), "Q implies R")

    # Prove R
    proof = newton.prove(R)

    return proof is not None


def example_modus_tollens():
    """
    Demonstrate Modus Tollens.
    Given: P → Q, ¬Q
    Prove: ¬P
    """
    print("\n" + "=" * 70)
    print("Example 3: Modus Tollens")
    print("=" * 70)

    newton = Newton(use_llm=False)

    # Create propositions
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))
    not_Q = create_formula(LogicOperator.NOT, Q)
    not_P = create_formula(LogicOperator.NOT, P)

    # Add axioms
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "P implies Q")
    newton.add_axiom(not_Q, "Q is false")

    # Prove ¬P
    proof = newton.prove(not_P)

    return proof is not None


def example_conjunction():
    """
    Demonstrate conjunction.
    Given: P, Q
    Prove: P ∧ Q
    """
    print("\n" + "=" * 70)
    print("Example 4: Conjunction")
    print("=" * 70)

    newton = Newton(use_llm=False)

    # Create propositions
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))
    P_and_Q = create_formula(LogicOperator.AND, P, Q)

    # Add axioms
    newton.add_axiom(P, "P is true")
    newton.add_axiom(Q, "Q is true")

    # Prove P ∧ Q
    proof = newton.prove(P_and_Q)

    return proof is not None


def example_complex_proof():
    """
    More complex proof combining multiple rules.
    Given: A, A → B, B → C, C → D
    Prove: D
    """
    print("\n" + "=" * 70)
    print("Example 5: Complex Multi-Step Proof")
    print("=" * 70)

    newton = Newton(use_llm=False)

    # Create propositions
    A = atomic_formula(create_term("A"))
    B = atomic_formula(create_term("B"))
    C = atomic_formula(create_term("C"))
    D = atomic_formula(create_term("D"))

    # Add axioms
    newton.add_axiom(A, "A is true")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, A, B), "A implies B")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, B, C), "B implies C")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, C, D), "C implies D")

    # Prove D
    proof = newton.prove(D)

    return proof is not None


def example_with_llm():
    """
    Example using LLM assistance (requires API key).
    """
    print("\n" + "=" * 70)
    print("Example 6: With LLM Assistance")
    print("=" * 70)

    try:
        newton = Newton(use_llm=True, llm_model="claude")

        # Create propositions
        P = atomic_formula(create_term("RainingToday"))
        Q = atomic_formula(create_term("GroundWet"))
        R = atomic_formula(create_term("NeedUmbrella"))

        # Add axioms
        newton.add_axiom(P, "It is raining today")
        newton.add_axiom(
            create_formula(LogicOperator.IMPLIES, P, Q),
            "If it rains, the ground gets wet"
        )
        newton.add_axiom(
            create_formula(LogicOperator.IMPLIES, Q, R),
            "If the ground is wet, we need an umbrella"
        )

        # Prove we need an umbrella
        proof = newton.prove(R, verbose=True)

        return proof is not None

    except Exception as e:
        print(f"⚠️  LLM example requires API key: {e}")
        print("Set ANTHROPIC_API_KEY or OPENAI_API_KEY environment variable")
        return False


def run_all_examples():
    """Run all example theorems"""
    print("\n" + "🔬" * 35)
    print("NEWTON THEOREM PROVER - EXAMPLES")
    print("🔬" * 35)

    examples = [
        ("Modus Ponens", example_modus_ponens),
        ("Hypothetical Syllogism", example_hypothetical_syllogism),
        ("Modus Tollens", example_modus_tollens),
        ("Conjunction", example_conjunction),
        ("Complex Multi-Step", example_complex_proof),
        ("With LLM", example_with_llm),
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
    run_all_examples()
