#!/usr/bin/env python3
"""
Newton - AI-Driven Theorem Prover
Command-line interface for interactive theorem proving.
"""

import argparse
import sys
from newton import Newton
from logic_engine import (
    LogicOperator, create_formula, atomic_formula, create_term
)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Newton - AI-Driven Theorem Prover",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run built-in demo
  python main.py --demo

  # Run example theorems
  python main.py --examples

  # Run with LLM assistance
  python main.py --llm claude

  # Interactive mode
  python main.py --interactive

For more information, see README.md
        """
    )

    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run the built-in demo'
    )

    parser.add_argument(
        '--examples',
        action='store_true',
        help='Run example theorems'
    )

    parser.add_argument(
        '--math',
        action='store_true',
        help='Run mathematical theorem examples'
    )

    parser.add_argument(
        '--llm',
        choices=['claude', 'openai', 'none'],
        default='none',
        help='LLM model to use for assistance (requires API key)'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Start interactive proof session'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    # Show help if no arguments
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n" + "=" * 70)
        print("Quick Start:")
        print("  python main.py --demo        # Run the demo")
        print("  python main.py --examples    # Run logic examples")
        print("  python main.py --math        # Run math examples")
        print("=" * 70)
        return

    # Run demo
    if args.demo:
        from newton import demo_propositional_logic
        demo_propositional_logic()
        return

    # Run examples
    if args.examples:
        from examples.basic_theorems import run_all_examples
        run_all_examples()
        return

    # Run math examples
    if args.math:
        from examples.math_theorems import run_math_examples
        run_math_examples()
        return

    # Interactive mode
    if args.interactive:
        run_interactive(use_llm=(args.llm != 'none'), llm_model=args.llm)
        return


def run_interactive(use_llm=False, llm_model='claude'):
    """Run interactive theorem proving session"""
    print("\n" + "=" * 70)
    print("NEWTON - Interactive Theorem Prover")
    print("=" * 70)

    if use_llm:
        print(f"🤖 LLM assistance enabled ({llm_model})")
    else:
        print("🔧 Running in symbolic-only mode")

    newton = Newton(use_llm=use_llm, llm_model=llm_model)

    print("\nCommands:")
    print("  axiom <name>        - Add an axiom (e.g., 'axiom P')")
    print("  implies <A> <B>     - Add A → B")
    print("  prove <goal>        - Attempt to prove goal")
    print("  list                - List current axioms")
    print("  stats               - Show statistics")
    print("  help                - Show this help")
    print("  quit                - Exit")

    axioms_dict = {}

    while True:
        try:
            cmd = input("\n> ").strip()

            if not cmd:
                continue

            parts = cmd.split()
            command = parts[0].lower()

            if command == 'quit' or command == 'exit':
                print("Goodbye!")
                break

            elif command == 'help':
                print("\nAvailable commands:")
                print("  axiom <name>        - Add an atomic axiom")
                print("  implies <A> <B>     - Add implication A → B")
                print("  prove <goal>        - Prove a goal")
                print("  list                - List axioms")
                print("  stats               - Show statistics")
                print("  demo                - Run quick demo")
                print("  quit                - Exit")

            elif command == 'axiom' and len(parts) >= 2:
                name = parts[1]
                formula = atomic_formula(create_term(name))
                newton.add_axiom(formula, f"{name} is true")
                axioms_dict[name] = formula
                print(f"✅ Added axiom: {name}")

            elif command == 'implies' and len(parts) >= 3:
                a_name = parts[1]
                b_name = parts[2]

                # Create or retrieve formulas
                if a_name not in axioms_dict:
                    axioms_dict[a_name] = atomic_formula(create_term(a_name))
                if b_name not in axioms_dict:
                    axioms_dict[b_name] = atomic_formula(create_term(b_name))

                implication = create_formula(
                    LogicOperator.IMPLIES,
                    axioms_dict[a_name],
                    axioms_dict[b_name]
                )
                newton.add_axiom(implication, f"{a_name} → {b_name}")
                print(f"✅ Added: {a_name} → {b_name}")

            elif command == 'prove' and len(parts) >= 2:
                goal_name = parts[1]

                if goal_name not in axioms_dict:
                    axioms_dict[goal_name] = atomic_formula(create_term(goal_name))

                goal = axioms_dict[goal_name]
                proof = newton.prove(goal, verbose=True)

                if not proof:
                    print("\n💡 Try adding more axioms or implications")

            elif command == 'list':
                print("\nCurrent axioms:")
                for i, axiom in enumerate(newton.logic_engine.axioms, 1):
                    print(f"  {i}. {axiom}")

            elif command == 'stats':
                stats = newton.get_statistics()
                print("\n📊 Statistics:")
                for key, value in stats.items():
                    print(f"  {key}: {value}")

            elif command == 'demo':
                print("\n🎬 Running quick demo...")
                run_quick_demo(newton, axioms_dict)

            else:
                print(f"Unknown command: {command}")
                print("Type 'help' for available commands")

        except KeyboardInterrupt:
            print("\n\nInterrupted. Type 'quit' to exit.")
        except Exception as e:
            print(f"Error: {e}")


def run_quick_demo(newton, axioms_dict):
    """Run a quick demonstration"""
    # Reset
    newton.reset()
    axioms_dict.clear()

    # Set up a simple proof
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))

    axioms_dict['P'] = P
    axioms_dict['Q'] = Q

    newton.add_axiom(P, "P is true")
    newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "P → Q")

    print("\nSetup:")
    print("  Axiom 1: P")
    print("  Axiom 2: P → Q")
    print("\nGoal: Prove Q")

    proof = newton.prove(Q, verbose=True)

    if proof:
        print("\n✨ Demo completed successfully!")
    else:
        print("\n⚠️  Demo proof failed")


if __name__ == "__main__":
    main()
