"""
Core symbolic logic engine for theorem proving.
Handles logic representation, inference rules, and proof steps.
"""

from dataclasses import dataclass
from typing import List, Set, Optional, Dict
from enum import Enum


class LogicOperator(Enum):
    AND = "∧"
    OR = "∨"
    NOT = "¬"
    IMPLIES = "→"
    IFF = "↔"
    FORALL = "∀"
    EXISTS = "∃"


@dataclass
class Term:
    """Represents a term in first-order logic"""
    name: str
    args: List['Term'] = None

    def __post_init__(self):
        if self.args is None:
            self.args = []

    def __str__(self):
        if not self.args:
            return self.name
        args_str = ", ".join(str(arg) for arg in self.args)
        return f"{self.name}({args_str})"

    def __hash__(self):
        return hash((self.name, tuple(self.args)))


@dataclass
class Formula:
    """Represents a logical formula"""
    operator: Optional[LogicOperator]
    operands: List['Formula']
    term: Optional[Term] = None
    variable: Optional[str] = None  # For quantifiers

    def __str__(self):
        if self.term:
            return str(self.term)

        if self.operator == LogicOperator.NOT:
            return f"¬{self.operands[0]}"

        if self.operator in [LogicOperator.FORALL, LogicOperator.EXISTS]:
            return f"{self.operator.value}{self.variable}. {self.operands[0]}"

        if len(self.operands) == 2:
            return f"({self.operands[0]} {self.operator.value} {self.operands[1]})"

        return str(self.term)

    def __hash__(self):
        return hash((self.operator, tuple(self.operands), self.term, self.variable))


class InferenceRule:
    """Base class for inference rules"""

    def apply(self, premises: List[Formula]) -> Optional[Formula]:
        raise NotImplementedError


class ModusPonens(InferenceRule):
    """Modus Ponens: From P and P→Q, derive Q"""

    def apply(self, premises: List[Formula]) -> Optional[Formula]:
        if len(premises) != 2:
            return None

        # Check if one premise is an implication and the other matches its antecedent
        for i, premise in enumerate(premises):
            other = premises[1 - i]
            if (premise.operator == LogicOperator.IMPLIES and
                len(premise.operands) == 2):
                antecedent, consequent = premise.operands
                if self._formulas_equal(antecedent, other):
                    return consequent

        return None

    def _formulas_equal(self, f1: Formula, f2: Formula) -> bool:
        return str(f1) == str(f2)


class ModusTollens(InferenceRule):
    """Modus Tollens: From P→Q and ¬Q, derive ¬P"""

    def apply(self, premises: List[Formula]) -> Optional[Formula]:
        if len(premises) != 2:
            return None

        for i, premise in enumerate(premises):
            other = premises[1 - i]
            if (premise.operator == LogicOperator.IMPLIES and
                len(premise.operands) == 2):
                antecedent, consequent = premise.operands
                # Check if other is ¬consequent
                if (other.operator == LogicOperator.NOT and
                    str(other.operands[0]) == str(consequent)):
                    return Formula(
                        operator=LogicOperator.NOT,
                        operands=[antecedent]
                    )

        return None


class Conjunction(InferenceRule):
    """Conjunction: From P and Q, derive P∧Q"""

    def apply(self, premises: List[Formula]) -> Optional[Formula]:
        if len(premises) != 2:
            return None

        return Formula(
            operator=LogicOperator.AND,
            operands=list(premises)
        )


class Simplification(InferenceRule):
    """Simplification: From P∧Q, derive P (or Q)"""

    def apply(self, premises: List[Formula]) -> Optional[List[Formula]]:
        if len(premises) != 1:
            return None

        premise = premises[0]
        if premise.operator == LogicOperator.AND:
            return premise.operands

        return None


class LogicEngine:
    """Main logic engine for symbolic reasoning"""

    def __init__(self):
        self.rules: List[InferenceRule] = [
            ModusPonens(),
            ModusTollens(),
            Conjunction(),
            Simplification()
        ]
        self.known_facts: Set[str] = set()
        self.axioms: List[Formula] = []

    def add_axiom(self, formula: Formula):
        """Add an axiom to the knowledge base"""
        self.axioms.append(formula)
        self.known_facts.add(str(formula))

    def add_fact(self, formula: Formula):
        """Add a proven fact"""
        self.known_facts.add(str(formula))

    def can_derive(self, goal: Formula, max_depth: int = 10) -> Optional[List[Formula]]:
        """
        Try to derive the goal formula from known facts and axioms.
        Returns the proof steps if successful, None otherwise.
        """
        # Check if goal is already known
        if str(goal) in self.known_facts:
            return [goal]

        # Try to derive using inference rules
        return self._search_proof(goal, max_depth)

    def _search_proof(self, goal: Formula, depth: int,
                      current_path: List[Formula] = None) -> Optional[List[Formula]]:
        """Depth-limited search for a proof"""
        if depth == 0:
            return None

        if current_path is None:
            current_path = []

        # Try each inference rule
        for rule in self.rules:
            # Try different combinations of known facts
            known_formulas = [f for f in self.axioms]

            for i, f1 in enumerate(known_formulas):
                # Try single premise rules
                result = rule.apply([f1])
                if result and str(result) == str(goal):
                    return current_path + [f1, result]

                # Try two premise rules
                for f2 in known_formulas[i+1:]:
                    result = rule.apply([f1, f2])
                    if result and str(result) == str(goal):
                        return current_path + [f1, f2, result]

                    # If result is new, add to known facts and recurse
                    if result and str(result) not in self.known_facts:
                        self.known_facts.add(str(result))
                        proof = self._search_proof(goal, depth - 1,
                                                   current_path + [f1, f2, result])
                        if proof:
                            return proof

        return None

    def verify_proof(self, proof_steps: List[tuple]) -> bool:
        """
        Verify that a sequence of proof steps is valid.
        Each step is (premises, rule_name, conclusion)
        """
        local_facts = set(str(f) for f in self.axioms)

        for premises, rule_name, conclusion in proof_steps:
            # Check all premises are available
            for premise in premises:
                if str(premise) not in local_facts:
                    return False

            # Find and apply the rule
            for rule in self.rules:
                if rule.__class__.__name__ == rule_name:
                    result = rule.apply(premises)
                    if result and str(result) == str(conclusion):
                        local_facts.add(str(conclusion))
                        break
            else:
                return False

        return True


def create_term(name: str, *args) -> Term:
    """Helper to create terms"""
    return Term(name, list(args))


def create_formula(operator: LogicOperator, *operands) -> Formula:
    """Helper to create formulas"""
    return Formula(operator, list(operands))


def atomic_formula(term: Term) -> Formula:
    """Create an atomic formula from a term"""
    return Formula(None, [], term=term)
