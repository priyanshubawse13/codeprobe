"""CLI entry point for CodeProbe."""

import argparse
import sys
from codeprobe.task import load_task, load_all_tasks
from codeprobe.prompt_builder import build_prompt, get_system_prompt
from codeprobe.grading.grader import grade_submission
from codeprobe.models import EvaluationResult, ExecutionResult
from codeprobe.analysis.reporter import generate_report, save_results


def get_agent(model_name: str):
    """Factory to create the right agent for a model string."""
    if model_name.startswith("openai/"):
        from codeprobe.agents.openai_agent import OpenAIAgent
        return OpenAIAgent(model_name)
    elif model_name.startswith("ollama/"):
        from codeprobe.agents.ollama_agent import OllamaAgent
        return OllamaAgent(model_name)
    else:
        raise ValueError(f"Unknown model provider: {model_name}")


def cmd_run(args):
    """Run a single task against a single model."""
    task = load_task(args.task)
    agent = get_agent(args.model)

    print(f"Task: {task.name} ({task.difficulty.value})")
    print(f"Model: {agent.model_name}")
    print("-" * 40)

    prompt = build_prompt(task)
    code = agent.generate_code(get_system_prompt(), prompt)

    print("Generated code:")
    print(code)
    print("-" * 40)

    grade = grade_submission(code, task)

    print(f"Passed: {grade.passed}")
    print(f"Score: {grade.score:.2f} ({grade.tests_passed}/{grade.tests_total})")
    print(f"Category: {grade.failure_category.value}")
    if grade.details:
        print(f"Details: {grade.details}")
    if grade.structural_issues:
        print(f"Structural: {', '.join(grade.structural_issues)}")


def cmd_benchmark(args):
    """Run all tasks against all models."""
    tasks = load_all_tasks(args.tasks_dir)
    models = [m.strip() for m in args.models.split(",")]
    results = []

    print(f"Running {len(tasks)} tasks against {len(models)} models...")

    for model_name in models:
        agent = get_agent(model_name)
        for task in tasks:
            print(f"  [{agent.model_name}] {task.name}...", end=" ")
            prompt = build_prompt(task)
            code = agent.generate_code(get_system_prompt(), prompt)
            grade = grade_submission(code, task)

            status = "PASS" if grade.passed else f"FAIL ({grade.failure_category.value})"
            print(status)

            results.append(EvaluationResult(
                task_id=task.id,
                model_name=agent.model_name,
                generated_code=code,
                execution=ExecutionResult(),
                grade=grade,
            ))

    report = generate_report(results)
    print("\n" + report)

    filepath = save_results(results)
    print(f"\nResults saved to: {filepath}")


def cmd_analyze(args):
    """Analyze saved results."""
    import json
    import os
    from codeprobe.models import GradeResult, FailureCategory

    results_dir = args.results_dir
    all_results = []

    for filename in os.listdir(results_dir):
        if filename.endswith(".json"):
            with open(os.path.join(results_dir, filename)) as f:
                data = json.load(f)
            for item in data:
                all_results.append(EvaluationResult(
                    task_id=item["task_id"],
                    model_name=item["model_name"],
                    generated_code="",
                    execution=ExecutionResult(duration_ms=item.get("duration_ms", 0)),
                    grade=GradeResult(
                        passed=item["passed"],
                        score=item["score"],
                        tests_passed=item["tests_passed"],
                        tests_total=item["tests_total"],
                        failure_category=FailureCategory(item["failure_category"]),
                        details=item.get("details", ""),
                    ),
                ))

    if not all_results:
        print("No results found.")
        return

    report = generate_report(all_results)
    print(report)


def main():
    parser = argparse.ArgumentParser(description="CodeProbe: Code Evaluation & Benchmarking")
    sub = parser.add_subparsers(dest="command")

    run_parser = sub.add_parser("run", help="Run a single task")
    run_parser.add_argument("--task", required=True, help="Path to task YAML")
    run_parser.add_argument("--model", required=True, help="Model string (e.g. ollama/tinyllama)")

    bench_parser = sub.add_parser("benchmark", help="Benchmark all tasks")
    bench_parser.add_argument("--tasks-dir", required=True, help="Directory of task YAMLs")
    bench_parser.add_argument("--models", required=True, help="Comma-separated model strings")

    analyze_parser = sub.add_parser("analyze", help="Analyze saved results")
    analyze_parser.add_argument("--results-dir", required=True, help="Results directory")

    args = parser.parse_args()

    if args.command == "run":
        cmd_run(args)
    elif args.command == "benchmark":
        cmd_benchmark(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
