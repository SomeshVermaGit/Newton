"""
LLM integration layer for theorem proving.
Uses AI to understand theorems, suggest strategies, and guide proof search.
"""

import os
from typing import List, Optional, Dict, Tuple
from logic_engine import Formula, LogicEngine, Term


class LLMProver:
    """Integrates LLM capabilities with symbolic reasoning"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude"):
        """
        Initialize LLM prover.

        Args:
            api_key: API key for the LLM service
            model: "claude" or "openai"
        """
        self.model = model
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY" if model == "claude" else "OPENAI_API_KEY")
        self.client = None

        if self.api_key:
            self._init_client()

    def _init_client(self):
        """Initialize the API client"""
        try:
            if self.model == "claude":
                import anthropic
                self.client = anthropic.Anthropic(api_key=self.api_key)
            else:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            print(f"Warning: {self.model} library not installed")
            self.client = None

    def parse_theorem(self, natural_language: str) -> Dict[str, any]:
        """
        Parse a theorem stated in natural language into structured form.

        Args:
            natural_language: Theorem in plain English

        Returns:
            Dictionary with premises, conclusion, and suggested approach
        """
        if not self.client:
            return self._fallback_parse(natural_language)

        prompt = f"""Parse this mathematical theorem into logical components:

Theorem: {natural_language}

Provide:
1. List of premises (assumptions)
2. The conclusion to prove
3. Suggested proof strategy
4. Any relevant lemmas or intermediate steps

Format as JSON with keys: premises, conclusion, strategy, lemmas"""

        try:
            if self.model == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.choices[0].message.content

            return self._extract_structure(content)
        except Exception as e:
            print(f"LLM parsing error: {e}")
            return self._fallback_parse(natural_language)

    def suggest_next_step(self, current_state: Dict, goal: str) -> str:
        """
        Suggest the next proof step based on current state.

        Args:
            current_state: Current known facts and context
            goal: The goal to prove

        Returns:
            Suggested next step
        """
        if not self.client:
            return "Try applying modus ponens or simplification rules."

        known_facts = current_state.get("facts", [])
        axioms = current_state.get("axioms", [])

        prompt = f"""Given this proof state, suggest the next logical step:

Known Facts:
{chr(10).join(f'- {fact}' for fact in known_facts)}

Axioms:
{chr(10).join(f'- {axiom}' for axiom in axioms)}

Goal: {goal}

What should be the next step in the proof? Be specific about which inference rule to use and on which statements."""

        try:
            if self.model == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.choices[0].message.content
        except Exception as e:
            print(f"LLM suggestion error: {e}")
            return "Try applying available inference rules to known facts."

    def generate_lemmas(self, theorem: str, goal: str) -> List[str]:
        """
        Generate potentially useful lemmas for proving the theorem.

        Args:
            theorem: The theorem statement
            goal: The goal to prove

        Returns:
            List of suggested lemmas
        """
        if not self.client:
            return []

        prompt = f"""For this theorem, suggest 3-5 useful lemmas that might help in the proof:

Theorem: {theorem}
Goal: {goal}

List intermediate results or helper statements that would make the proof easier."""

        try:
            if self.model == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1500,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.choices[0].message.content

            # Extract lemmas from response
            lemmas = []
            for line in content.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    lemma = line.lstrip('0123456789.-) ')
                    if lemma:
                        lemmas.append(lemma)
            return lemmas
        except Exception as e:
            print(f"LLM lemma generation error: {e}")
            return []

    def evaluate_proof_step(self, step: str, context: Dict) -> float:
        """
        Evaluate how promising a proof step is (0.0 to 1.0).

        Args:
            step: The proposed proof step
            context: Current proof context

        Returns:
            Score between 0 and 1
        """
        if not self.client:
            return 0.5  # Neutral score

        prompt = f"""Rate this proof step from 0.0 to 1.0 based on how likely it is to lead to a successful proof:

Proof Step: {step}
Context: {context.get('goal', 'unknown goal')}

Reply with just a number between 0.0 and 1.0."""

        try:
            if self.model == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=50,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text.strip()
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.choices[0].message.content.strip()

            # Extract numeric score
            score = float(content.split()[0])
            return max(0.0, min(1.0, score))
        except Exception as e:
            print(f"LLM evaluation error: {e}")
            return 0.5

    def explain_proof(self, proof_steps: List[Tuple]) -> str:
        """
        Generate a natural language explanation of a proof.

        Args:
            proof_steps: List of (premises, rule, conclusion) tuples

        Returns:
            Human-readable proof explanation
        """
        if not self.client:
            return self._format_proof_basic(proof_steps)

        proof_text = "\n".join(
            f"Step {i+1}: Apply {rule} to {premises} → {conclusion}"
            for i, (premises, rule, conclusion) in enumerate(proof_steps)
        )

        prompt = f"""Explain this formal proof in clear, natural language:

{proof_text}

Make it understandable for someone learning logic."""

        try:
            if self.model == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            else:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.choices[0].message.content
        except Exception as e:
            print(f"LLM explanation error: {e}")
            return self._format_proof_basic(proof_steps)

    def _fallback_parse(self, text: str) -> Dict:
        """Simple fallback parser when LLM is unavailable"""
        return {
            "premises": [],
            "conclusion": text,
            "strategy": "direct proof",
            "lemmas": []
        }

    def _extract_structure(self, llm_response: str) -> Dict:
        """Extract structured data from LLM response"""
        import json
        try:
            # Try to parse as JSON
            return json.loads(llm_response)
        except:
            # Fallback to simple extraction
            return {
                "premises": [],
                "conclusion": "",
                "strategy": llm_response,
                "lemmas": []
            }

    def _format_proof_basic(self, proof_steps: List[Tuple]) -> str:
        """Basic proof formatting without LLM"""
        lines = ["Proof:"]
        for i, (premises, rule, conclusion) in enumerate(proof_steps):
            lines.append(f"{i+1}. {conclusion} (by {rule} on {premises})")
        return "\n".join(lines)
