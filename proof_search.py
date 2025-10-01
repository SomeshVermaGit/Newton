"""
Hybrid proof search combining symbolic reasoning with LLM guidance.
Implements best-first search with AI heuristics.
"""

from typing import List, Optional, Set, Tuple, Dict
from dataclasses import dataclass, field
import heapq
from logic_engine import Formula, LogicEngine, InferenceRule
from llm_prover import LLMProver


@dataclass(order=True)
class ProofNode:
    """Node in the proof search tree"""
    priority: float
    depth: int
    formula: Formula = field(compare=False)
    parent: Optional['ProofNode'] = field(default=None, compare=False)
    rule_used: Optional[str] = field(default=None, compare=False)
    premises: List[Formula] = field(default_factory=list, compare=False)

    def get_path(self) -> List['ProofNode']:
        """Get the path from root to this node"""
        path = []
        current = self
        while current:
            path.append(current)
            current = current.parent
        return list(reversed(path))


class HybridProofSearch:
    """
    Combines symbolic proof search with LLM guidance.
    Uses best-first search where LLM provides heuristic values.
    """

    def __init__(self, logic_engine: LogicEngine, llm_prover: Optional[LLMProver] = None):
        self.logic_engine = logic_engine
        self.llm_prover = llm_prover
        self.visited: Set[str] = set()
        self.max_depth = 15
        self.use_llm_heuristic = llm_prover is not None

    def search(self, goal: Formula, max_iterations: int = 1000) -> Optional[List[Tuple]]:
        """
        Search for a proof of the goal formula.

        Args:
            goal: The formula to prove
            max_iterations: Maximum search iterations

        Returns:
            List of proof steps or None if no proof found
        """
        # Check if goal is already known
        if str(goal) in self.logic_engine.known_facts:
            return [([], "Axiom", goal)]

        # Initialize search
        self.visited.clear()
        start_nodes = self._create_start_nodes()
        open_set = []

        for node in start_nodes:
            heapq.heappush(open_set, node)

        iterations = 0

        while open_set and iterations < max_iterations:
            iterations += 1

            # Get most promising node
            current = heapq.heappop(open_set)

            # Skip if already visited
            formula_str = str(current.formula)
            if formula_str in self.visited:
                continue
            self.visited.add(formula_str)

            # Check if we've reached the goal
            if self._formulas_match(current.formula, goal):
                return self._extract_proof(current)

            # Don't expand beyond max depth
            if current.depth >= self.max_depth:
                continue

            # Generate successor nodes
            successors = self._generate_successors(current, goal)

            for successor in successors:
                if str(successor.formula) not in self.visited:
                    heapq.heappush(open_set, successor)

        return None  # No proof found

    def _create_start_nodes(self) -> List[ProofNode]:
        """Create initial nodes from axioms"""
        nodes = []
        for axiom in self.logic_engine.axioms:
            node = ProofNode(
                priority=0.0,
                depth=0,
                formula=axiom,
                parent=None,
                rule_used="Axiom",
                premises=[]
            )
            nodes.append(node)
        return nodes

    def _generate_successors(self, node: ProofNode, goal: Formula) -> List[ProofNode]:
        """Generate successor nodes by applying inference rules"""
        successors = []

        # Get all available formulas up to this point
        path = node.get_path()
        available_formulas = [n.formula for n in path]

        # Try each inference rule
        for rule in self.logic_engine.rules:
            # Try single-premise rules
            for formula in available_formulas:
                result = rule.apply([formula])
                if result:
                    successor = self._create_successor(
                        node, result, rule, [formula], goal
                    )
                    if successor:
                        successors.append(successor)

            # Try two-premise rules
            for i, f1 in enumerate(available_formulas):
                for f2 in available_formulas[i:]:
                    result = rule.apply([f1, f2])
                    if result:
                        successor = self._create_successor(
                            node, result, rule, [f1, f2], goal
                        )
                        if successor:
                            successors.append(successor)

        return successors

    def _create_successor(self, parent: ProofNode, formula: Formula,
                         rule: InferenceRule, premises: List[Formula],
                         goal: Formula) -> Optional[ProofNode]:
        """Create a successor node with heuristic evaluation"""

        # Skip if we've seen this formula
        if str(formula) in self.visited:
            return None

        # Calculate priority (lower is better)
        priority = self._calculate_priority(formula, goal, parent.depth + 1)

        return ProofNode(
            priority=priority,
            depth=parent.depth + 1,
            formula=formula,
            parent=parent,
            rule_used=rule.__class__.__name__,
            premises=premises
        )

    def _calculate_priority(self, formula: Formula, goal: Formula, depth: int) -> float:
        """
        Calculate priority for a formula.
        Lower priority = more promising.
        """
        # Base priority on depth (prefer shorter proofs)
        priority = depth

        # Syntactic similarity to goal
        similarity = self._syntactic_similarity(formula, goal)
        priority -= similarity * 5  # Boost similar formulas

        # LLM heuristic if available
        if self.use_llm_heuristic and self.llm_prover:
            context = {"goal": str(goal)}
            llm_score = self.llm_prover.evaluate_proof_step(str(formula), context)
            priority -= llm_score * 10  # Strong boost for LLM-preferred steps

        return priority

    def _syntactic_similarity(self, f1: Formula, f2: Formula) -> float:
        """
        Calculate syntactic similarity between formulas (0.0 to 1.0).
        Simple string-based similarity.
        """
        s1 = str(f1)
        s2 = str(f2)

        if s1 == s2:
            return 1.0

        # Simple substring matching
        common = sum(1 for c in s1 if c in s2)
        max_len = max(len(s1), len(s2))

        return common / max_len if max_len > 0 else 0.0

    def _formulas_match(self, f1: Formula, f2: Formula) -> bool:
        """Check if two formulas match"""
        return str(f1) == str(f2)

    def _extract_proof(self, goal_node: ProofNode) -> List[Tuple]:
        """Extract proof steps from the goal node"""
        path = goal_node.get_path()
        proof_steps = []

        for node in path:
            if node.rule_used and node.rule_used != "Axiom":
                proof_steps.append((
                    node.premises,
                    node.rule_used,
                    node.formula
                ))

        return proof_steps


class ProofVerifier:
    """Verifies the correctness of proofs"""

    def __init__(self, logic_engine: LogicEngine):
        self.logic_engine = logic_engine

    def verify(self, proof_steps: List[Tuple], goal: Formula) -> Tuple[bool, str]:
        """
        Verify a proof is valid.

        Args:
            proof_steps: List of (premises, rule_name, conclusion) tuples
            goal: The formula that should be proven

        Returns:
            (is_valid, message)
        """
        if not proof_steps:
            return False, "Empty proof"

        # Track available formulas
        available = set(str(f) for f in self.logic_engine.axioms)

        for i, (premises, rule_name, conclusion) in enumerate(proof_steps):
            # Check all premises are available
            for premise in premises:
                if str(premise) not in available:
                    return False, f"Step {i+1}: Premise {premise} not available"

            # Verify rule application
            rule = self._get_rule(rule_name)
            if not rule:
                return False, f"Step {i+1}: Unknown rule {rule_name}"

            result = rule.apply(premises)
            if not result or str(result) != str(conclusion):
                return False, f"Step {i+1}: Invalid application of {rule_name}"

            # Add conclusion to available formulas
            available.add(str(conclusion))

        # Check that final conclusion matches goal
        final_conclusion = proof_steps[-1][2]
        if str(final_conclusion) != str(goal):
            return False, f"Proof concludes {final_conclusion}, not {goal}"

        return True, "Proof is valid"

    def _get_rule(self, rule_name: str) -> Optional[InferenceRule]:
        """Get inference rule by name"""
        for rule in self.logic_engine.rules:
            if rule.__class__.__name__ == rule_name:
                return rule
        return None


def format_proof(proof_steps: List[Tuple]) -> str:
    """Format proof steps for display"""
    if not proof_steps:
        return "No proof steps"

    lines = ["Proof:"]
    for i, (premises, rule, conclusion) in enumerate(proof_steps, 1):
        premises_str = ", ".join(str(p) for p in premises)
        lines.append(f"  {i}. {conclusion}")
        lines.append(f"     (by {rule} on [{premises_str}])")

    return "\n".join(lines)
