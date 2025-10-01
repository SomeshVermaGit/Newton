"""
Newton - AI-Driven Theorem Prover
Main coordinator that combines symbolic reasoning with LLM capabilities.
"""

from typing import Optional, Dict, List, Tuple
from logic_engine import (
    LogicEngine, Formula, Term, LogicOperator,
    create_formula, atomic_formula, create_term
)
from llm_prover import LLMProver
from proof_search import HybridProofSearch, ProofVerifier, format_proof


class Newton:
    """
    Main theorem prover that coordinates symbolic and ML approaches.
    """

    def __init__(self, use_llm: bool = True, llm_model: str = "claude"):
        """
        Initialize Newton theorem prover.

        Args:
            use_llm: Whether to use LLM assistance
            llm_model: Which LLM to use ("claude" or "openai")
        """
        self.logic_engine = LogicEngine()
        self.llm_prover = LLMProver(model=llm_model) if use_llm else None
        self.proof_search = HybridProofSearch(self.logic_engine, self.llm_prover)
        self.verifier = ProofVerifier(self.logic_engine)
        self.use_llm = use_llm

    def add_axiom(self, formula: Formula, description: str = ""):
        """
        Add an axiom to the knowledge base.

        Args:
            formula: The axiom formula
            description: Optional human-readable description
        """
        self.logic_engine.add_axiom(formula)
        if description:
            print(f"Added axiom: {description}")
            print(f"  {formula}")

    def prove(self, goal: Formula, verbose: bool = True) -> Optional[List[Tuple]]:
        """
        Attempt to prove a theorem.

        Args:
            goal: The formula to prove
            verbose: Whether to print progress

        Returns:
            Proof steps if successful, None otherwise
        """
        if verbose:
            print(f"\n🎯 Goal: {goal}")
            print("🔍 Searching for proof...\n")

        # Get LLM suggestions if available
        if self.use_llm and self.llm_prover:
            context = {
                "facts": [str(f) for f in self.logic_engine.axioms],
                "axioms": [str(f) for f in self.logic_engine.axioms],
                "goal": str(goal)
            }
            suggestion = self.llm_prover.suggest_next_step(context, str(goal))
            if verbose:
                print(f"💡 LLM Strategy:\n{suggestion}\n")

        # Perform proof search
        proof = self.proof_search.search(goal)

        if proof:
            # Verify the proof
            is_valid, message = self.verifier.verify(proof, goal)

            if is_valid:
                if verbose:
                    print("✅ Proof found and verified!\n")
                    print(format_proof(proof))

                    # Get natural language explanation if LLM available
                    if self.use_llm and self.llm_prover:
                        print("\n📖 Explanation:")
                        explanation = self.llm_prover.explain_proof(proof)
                        print(explanation)

                return proof
            else:
                if verbose:
                    print(f"❌ Proof verification failed: {message}")
                return None
        else:
            if verbose:
                print("❌ No proof found within search limits")

                # Get LLM assistance for debugging
                if self.use_llm and self.llm_prover:
                    lemmas = self.llm_prover.generate_lemmas(
                        f"Prove {goal}",
                        str(goal)
                    )
                    if lemmas:
                        print("\n💭 Suggested lemmas to try:")
                        for lemma in lemmas:
                            print(f"  • {lemma}")

            return None

    def prove_from_text(self, theorem_text: str, verbose: bool = True) -> Optional[List[Tuple]]:
        """
        Attempt to prove a theorem stated in natural language.

        Args:
            theorem_text: Theorem in plain English
            verbose: Whether to print progress

        Returns:
            Proof steps if successful, None otherwise
        """
        if not self.use_llm or not self.llm_prover:
            print("❌ LLM required for natural language parsing")
            return None

        if verbose:
            print(f"📝 Parsing: {theorem_text}")

        # Parse theorem using LLM
        parsed = self.llm_prover.parse_theorem(theorem_text)

        if verbose:
            print(f"\n📋 Parsed structure:")
            print(f"  Strategy: {parsed.get('strategy', 'unknown')}")
            if parsed.get('premises'):
                print(f"  Premises: {parsed['premises']}")
            print(f"  Conclusion: {parsed.get('conclusion', 'unknown')}")

        # Note: Full natural language to logic conversion would require
        # more sophisticated parsing. For now, this provides structure.

        print("\n⚠️  Manual formula construction still required for formal proving")
        return None

    def interactive_prove(self, goal: Formula):
        """
        Interactive proof session with step-by-step guidance.

        Args:
            goal: The formula to prove
        """
        print(f"\n🎓 Interactive Proof Session")
        print(f"Goal: {goal}\n")

        current_facts = list(self.logic_engine.axioms)
        step = 1

        while True:
            print(f"\n--- Step {step} ---")
            print("Available facts:")
            for i, fact in enumerate(current_facts, 1):
                print(f"  {i}. {fact}")

            if str(goal) in [str(f) for f in current_facts]:
                print(f"\n✅ Goal reached! {goal} is proven.")
                break

            print("\nOptions:")
            print("  1. Apply inference rule")
            print("  2. Get LLM suggestion")
            print("  3. Auto-complete proof")
            print("  4. Quit")

            choice = input("\nChoice: ").strip()

            if choice == "1":
                self._apply_rule_interactive(current_facts)
            elif choice == "2" and self.use_llm:
                context = {
                    "facts": [str(f) for f in current_facts],
                    "axioms": [str(f) for f in self.logic_engine.axioms],
                    "goal": str(goal)
                }
                suggestion = self.llm_prover.suggest_next_step(context, str(goal))
                print(f"\n💡 Suggestion:\n{suggestion}")
            elif choice == "3":
                proof = self.prove(goal, verbose=True)
                break
            elif choice == "4":
                print("Exiting interactive session")
                break

            step += 1

    def _apply_rule_interactive(self, current_facts: List[Formula]):
        """Helper for interactive rule application"""
        print("\nAvailable rules:")
        for i, rule in enumerate(self.logic_engine.rules, 1):
            print(f"  {i}. {rule.__class__.__name__}")

        # Simplified - full implementation would allow selecting facts and applying rules
        print("\n(Rule application simplified for demo)")

    def get_statistics(self) -> Dict:
        """Get statistics about the current session"""
        return {
            "axioms": len(self.logic_engine.axioms),
            "known_facts": len(self.logic_engine.known_facts),
            "inference_rules": len(self.logic_engine.rules),
            "llm_enabled": self.use_llm,
            "visited_states": len(self.proof_search.visited)
        }

    def reset(self):
        """Reset the prover state"""
        self.logic_engine = LogicEngine()
        self.proof_search = HybridProofSearch(self.logic_engine, self.llm_prover)
        self.verifier = ProofVerifier(self.logic_engine)


def demo_propositional_logic():
    """Demonstrate proving a simple propositional theorem"""
    print("=" * 60)
    print("NEWTON - AI-Driven Theorem Prover Demo")
    print("=" * 60)

    # Create prover (without LLM for demo to work without API keys)
    newton = Newton(use_llm=False)

    # Define simple propositions
    P = atomic_formula(create_term("P"))
    Q = atomic_formula(create_term("Q"))
    R = atomic_formula(create_term("R"))

    # Add axioms
    print("\n📚 Setting up axioms:")
    newton.add_axiom(P, "Axiom 1: P is true")
    newton.add_axiom(
        create_formula(LogicOperator.IMPLIES, P, Q),
        "Axiom 2: P implies Q"
    )
    newton.add_axiom(
        create_formula(LogicOperator.IMPLIES, Q, R),
        "Axiom 3: Q implies R"
    )

    # Try to prove R
    print("\n" + "=" * 60)
    goal = R
    proof = newton.prove(goal)

    if proof:
        print("\n✨ Successfully proved the theorem!")
    else:
        print("\n⚠️  Could not prove the theorem")

    # Show statistics
    print("\n" + "=" * 60)
    print("📊 Statistics:")
    stats = newton.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    demo_propositional_logic()
