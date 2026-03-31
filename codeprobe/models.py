from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Difficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class FailureCategory(Enum):
    PASS = "pass"
    LOGIC_BUG = "logic_bug"
    PROMPT_MISINTERPRETATION = "prompt_misinterpretation"
    SHORTCUT_TAKING = "shortcut_taking"
    EDGE_CASE_MISS = "edge_case_miss"
    RUNTIME_ERROR = "runtime_error"
    TIMEOUT = "timeout"
    SYNTAX_ERROR = "syntax_error"
    STRUCTURAL_VIOLATION = "structural_violation"


@dataclass
class TestCase:
    input_expr: str
    expected: str
    description: str = ""


@dataclass
class StructuralCheck:
    name: str
    rule: str
    value: object = None


@dataclass
class GradingConfig:
    grading_type: str = "unit_test"
    timeout_seconds: int = 10
    test_cases: list[TestCase] = field(default_factory=list)
    structural_checks: list[StructuralCheck] = field(default_factory=list)


@dataclass
class Task:
    id: str
    name: str
    difficulty: Difficulty
    category: str
    prompt: str
    grading: GradingConfig
    tags: list[str] = field(default_factory=list)


@dataclass
class ExecutionResult:
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    timed_out: bool = False
    duration_ms: float = 0


@dataclass
class GradeResult:
    passed: bool = False
    score: float = 0.0
    tests_passed: int = 0
    tests_total: int = 0
    failure_category: FailureCategory = FailureCategory.PASS
    details: str = ""
    structural_issues: list[str] = field(default_factory=list)


@dataclass
class EvaluationResult:
    task_id: str
    model_name: str
    generated_code: str
    execution: ExecutionResult
    grade: GradeResult
    raw_response: str = ""
