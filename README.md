# Newton - AI-Driven Theorem Prover

An intelligent theorem proving system that combines symbolic logic reasoning with Large Language Model (LLM) guidance to prove mathematical theorems.

## Overview

Newton merges two powerful approaches:
- **Symbolic Reasoning**: Rigorous formal logic with inference rules
- **AI Guidance**: LLM-powered proof strategy and heuristics

This hybrid approach allows Newton to:
- Prove propositional and first-order logic theorems
- Provide natural language explanations of proofs
- Suggest proof strategies and lemmas
- Verify proof correctness rigorously

## Features

### Core Capabilities
- ✅ **Symbolic Logic Engine**: First-order logic with inference rules (Modus Ponens, Modus Tollens, etc.)
- ✅ **LLM Integration**: Claude and OpenAI API support for intelligent guidance
- ✅ **Hybrid Proof Search**: Best-first search with AI heuristics
- ✅ **Proof Verification**: Rigorous validation of proof steps
- ✅ **Natural Language**: Parse theorems and explain proofs in plain English
- ✅ **Interactive Mode**: Step-by-step guided proving

### Supported Logic
- Propositional logic (AND, OR, NOT, IMPLIES, IFF)
- First-order logic with quantifiers (∀, ∃)
- Inference rules: Modus Ponens, Modus Tollens, Conjunction, Simplification
- Extensible rule system

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd Newton

# Install dependencies
pip install -r requirements.txt
```

### Requirements
- Python 3.8+
- openai (for OpenAI API)
- anthropic (for Claude API)
- sympy (for mathematical computation)
- z3-solver (optional, for SMT solving)

### API Keys (Optional)

For LLM assistance, set your API key:

```bash
# For Claude
export ANTHROPIC_API_KEY="your-key-here"

# For OpenAI
export OPENAI_API_KEY="your-key-here"
```

Newton works without API keys using symbolic reasoning only.

## Quick Start

### Run the Demo

```bash
python main.py --demo
```

This demonstrates proving `R` from axioms:
- P is true
- P → Q
- Q → R

### Run Examples

```bash
# Logic examples
python main.py --examples

# Mathematical theorems
python main.py --math
```

### Interactive Mode

```bash
python main.py --interactive
```

Example session:
```
> axiom P
✅ Added axiom: P

> implies P Q
✅ Added: P → Q

> prove Q
🎯 Goal: Q
🔍 Searching for proof...
✅ Proof found!
```

## Usage

### Python API

```python
from newton import Newton
from logic_engine import create_formula, atomic_formula, create_term, LogicOperator

# Create prover
newton = Newton(use_llm=True, llm_model="claude")

# Define propositions
P = atomic_formula(create_term("P"))
Q = atomic_formula(create_term("Q"))

# Add axioms
newton.add_axiom(P, "P is true")
newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "P implies Q")

# Prove theorem
proof = newton.prove(Q, verbose=True)

if proof:
    print("Theorem proven!")
```

### Command-Line Interface

```bash
# Run with LLM assistance
python main.py --llm claude --interactive

# Run examples with verbose output
python main.py --examples --verbose

# Show help
python main.py --help
```

## Architecture

### Components

1. **logic_engine.py**: Core symbolic logic
   - Formula representation
   - Inference rules
   - Proof verification

2. **llm_prover.py**: AI integration layer
   - Theorem parsing
   - Proof strategy suggestions
   - Lemma generation
   - Natural language explanations

3. **proof_search.py**: Hybrid search algorithm
   - Best-first search
   - LLM-guided heuristics
   - Proof extraction

4. **newton.py**: Main coordinator
   - Orchestrates symbolic + AI
   - High-level API
   - Session management

5. **main.py**: CLI interface
   - Interactive proving
   - Example runners
   - User interface

### Proof Search Strategy

Newton uses **best-first search** where:
1. Nodes are formulas derived from axioms
2. Priority combines:
   - Proof depth (prefer shorter proofs)
   - Syntactic similarity to goal
   - LLM evaluation scores
3. Search terminates when goal is derived

### LLM Integration

The LLM assists by:
- **Parsing**: Converting natural language to structured theorems
- **Strategy**: Suggesting which rules to apply
- **Heuristics**: Scoring proof steps for search guidance
- **Explanation**: Converting formal proofs to readable text

## Examples

### Example 1: Modus Ponens

```python
# Given: P, P → Q
# Prove: Q

newton = Newton(use_llm=False)
newton.add_axiom(P, "P is true")
newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q), "P → Q")
proof = newton.prove(Q)
```

### Example 2: Hypothetical Syllogism

```python
# Given: P, P → Q, Q → R
# Prove: R

newton.add_axiom(P)
newton.add_axiom(create_formula(LogicOperator.IMPLIES, P, Q))
newton.add_axiom(create_formula(LogicOperator.IMPLIES, Q, R))
proof = newton.prove(R)
```

### Example 3: With LLM

```python
# Natural language theorem
theorem = "If it rains, the ground gets wet. It is raining. Therefore, the ground is wet."

newton = Newton(use_llm=True)
parsed = newton.llm_prover.parse_theorem(theorem)
# Then construct formal proof...
```

## Testing

Run the test suite:

```bash
# All logic examples
python examples/basic_theorems.py

# Mathematical theorems
python examples/math_theorems.py
```

## Limitations

Current limitations:
- Limited to propositional and simple first-order logic
- No automated natural language to formal logic conversion (yet)
- Proof search may timeout on complex theorems
- LLM guidance requires API access and credits

## Future Enhancements

Planned features:
- [ ] Full natural language parsing
- [ ] Integration with Z3 SMT solver
- [ ] Proof by induction
- [ ] Mathematical theorem library
- [ ] Proof visualization
- [ ] Web interface
- [ ] Collaborative proving

## Contributing

Contributions welcome! Areas to explore:
- Additional inference rules
- Better heuristics
- Natural language processing
- Mathematical domain knowledge
- Proof strategies

## License

MIT License - see LICENSE file

## Acknowledgments

Built with:
- Anthropic Claude API
- OpenAI API
- SymPy for symbolic mathematics
- Z3 theorem prover

Inspired by:
- Lean theorem prover
- Coq proof assistant
- Isabelle/HOL
- Modern AI research in automated reasoning

## Contact

For questions, issues, or contributions, please open a GitHub issue.

---

**Newton** - Proving theorems at the intersection of logic and intelligence.
