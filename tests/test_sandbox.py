import pytest
from codeprobe.execution.sandbox import execute_code


class TestSandbox:
    def test_simple_execution(self):
        result = execute_code("x = 42", "x", timeout=5)
        assert result.exit_code == 0
        assert result.stdout == "42"

    def test_function_execution(self):
        code = "def add(a, b):\n    return a + b"
        result = execute_code(code, "add(2, 3)", timeout=5)
        assert result.stdout == "5"

    def test_syntax_error(self):
        result = execute_code("def foo(:", "foo()", timeout=5)
        assert result.exit_code != 0
        assert "SyntaxError" in result.stderr

    def test_timeout(self):
        code = "import time\ntime.sleep(10)"
        result = execute_code(code, "None", timeout=2)
        assert result.timed_out

    def test_runtime_error(self):
        code = "def foo():\n    return 1/0"
        result = execute_code(code, "foo()", timeout=5)
        assert result.exit_code != 0
        assert "ZeroDivisionError" in result.stderr
