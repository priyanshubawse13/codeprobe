"""Output validation utilities."""


def normalize_output(output: str) -> str:
    """Normalize output for comparison."""
    return output.strip().lower().replace(" ", "")


def outputs_match(actual: str, expected: str, strict: bool = True) -> bool:
    """Compare outputs with optional strict/loose matching."""
    if strict:
        return actual.strip() == expected.strip()
    return normalize_output(actual) == normalize_output(expected)
