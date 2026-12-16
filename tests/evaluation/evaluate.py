"""Small local benchmark runner for intent classification."""

import json
from pathlib import Path

from langchain_core.messages import HumanMessage

from src.agent.nodes.triage import triage_node


def main() -> None:
    cases = json.loads(Path(__file__).with_name("test_cases.json").read_text(encoding="utf-8"))
    correct = sum(
        triage_node({"messages": [HumanMessage(content=case["input"])]})["intent"]
        == case["expected_policy"]
        for case in cases
    )
    print(f"Intent accuracy: {correct}/{len(cases)} ({correct / len(cases):.1%})")


if __name__ == "__main__":
    main()
