import csv
import json
import time
from pathlib import Path

from app.agents.supervisor_agent import supervisor_agent

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "evaluation_dataset.json"
RESULTS_PATH = BASE_DIR / "routing_results.csv"


def main():
    with DATASET_PATH.open("r", encoding="utf-8-sig") as file:
        test_cases = json.load(file)

    results = []
    correct = 0
    total_time = 0.0

    print("\nMAILPILOT ROUTING EVALUATION")
    print("=" * 55)

    for case in test_cases:
        start = time.perf_counter()

        try:
            output = supervisor_agent(
                subject=case["subject"],
                body=case["body"]
            )

            elapsed = time.perf_counter() - start
            actual_route = output.get("route", "error")
            success = output.get("success", False)

            if not success:
                actual_route = "error"

        except Exception as error:
            elapsed = time.perf_counter() - start
            actual_route = "error"
            print(f"\n{case['id']} failed: {error}")

        expected_route = case["expected_route"]
        is_correct = actual_route == expected_route

        if is_correct:
            correct += 1

        total_time += elapsed

        results.append({
            "id": case["id"],
            "subject": case["subject"],
            "expected_route": expected_route,
            "actual_route": actual_route,
            "correct": is_correct,
            "processing_time_seconds": round(elapsed, 3)
        })

        print(
            f"{case['id']} | Expected: {expected_route} | "
            f"Actual: {actual_route} | "
            f"{'PASS' if is_correct else 'FAIL'} | "
            f"{elapsed:.2f}s"
        )

    accuracy = (correct / len(test_cases)) * 100 if test_cases else 0
    average_time = total_time / len(test_cases) if test_cases else 0

    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("EVALUATION SUMMARY")
    print("=" * 55)
    print(f"Total test emails: {len(test_cases)}")
    print(f"Correct routes: {correct}/{len(test_cases)}")
    print(f"Routing accuracy: {accuracy:.2f}%")
    print(f"Average processing time: {average_time:.2f}s")
    print(f"Results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()

