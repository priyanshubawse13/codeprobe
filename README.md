# CodeProbe: Automated Code Evaluation & Model Benchmarking Framework

A Python framework that generates self-contained coding challenges with automated graders, runs frontier LLM coding agents against them, and analyzes failure patterns to identify systematic capability gaps.

## What It Does

1. **Task Authoring**: Define coding challenges with prompts, test cases, and grading rubrics
2. **Sandboxed Execution**: Run model-generated code safely via subprocess or Docker
3. **Multi-Model Evaluation**: Test GPT-4, Llama 3, Code Llama, and others simultaneously
4. **Failure Analysis**: Classify errors into a taxonomy (logic bugs, prompt misinterpretation, shortcut-taking, edge case misses)
5. **Analytics**: Generate pass rates, failure breakdowns, and comparative reports

## Architecture

```
Tasks (YAML) -> Prompt Generation -> LLM Agents -> Code Output
    -> Sandboxed Execution -> Grading (unit tests + AST + output)
        -> Failure Classification -> Analytics Dashboard
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Run a single task against a model
python -m codeprobe.cli run --task tasks/two_sum.yaml --model ollama/tinyllama

# Run all tasks against all configured models
python -m codeprobe.cli benchmark --tasks-dir tasks/ --models ollama/tinyllama,ollama/llama3

# Analyze results
python -m codeprobe.cli analyze --results-dir results/
```

## Task Format

Tasks are defined in YAML:

```yaml
id: two_sum
name: Two Sum
difficulty: easy
category: algorithms
prompt: |
  Write a Python function `two_sum(nums, target)` that returns
  indices of two numbers that add up to the target.
grading:
  type: unit_test
  timeout_seconds: 10
  test_cases:
    - input: "two_sum([2, 7, 11, 15], 9)"
      expected: "[0, 1]"
    - input: "two_sum([3, 2, 4], 6)"
      expected: "[1, 2]"
  structural_checks:
    - no_builtin_sort: true
    - max_complexity: O(n)
```

## Project Structure

```
codeprobe/
├── codeprobe/
│   ├── __init__.py
│   ├── cli.py              # CLI entry point
│   ├── config.py            # Settings
│   ├── task.py              # Task loading and validation
│   ├── prompt_builder.py    # Prompt generation for models
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py          # Base agent interface
│   │   ├── openai_agent.py  # OpenAI GPT-4 agent
│   │   └── ollama_agent.py  # Local Ollama agent
│   ├── execution/
│   │   ├── __init__.py
│   │   ├── sandbox.py       # Subprocess sandbox
│   │   └── runner.py        # Code execution orchestrator
│   ├── grading/
│   │   ├── __init__.py
│   │   ├── grader.py        # Main grading logic
│   │   ├── unit_test.py     # Unit test grader
│   │   ├── ast_checker.py   # AST structural analysis
│   │   └── output_validator.py  # Output comparison
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── classifier.py    # Failure taxonomy classifier
│   │   └── reporter.py      # Analytics and reporting
│   └── models.py            # Data models
├── tasks/
│   ├── two_sum.yaml
│   ├── reverse_linked_list.yaml
│   ├── rate_limiter.yaml
│   └── csv_parser.yaml
├── tests/
│   ├── test_task.py
│   ├── test_grader.py
│   ├── test_sandbox.py
│   ├── test_classifier.py
│   └── test_prompt_builder.py
├── .github/workflows/ci.yml
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## License

MIT
