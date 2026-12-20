"""Small local benchmark runner for intent classification."""

import json
import time
from pathlib import Path

from langchain_core.messages import HumanMessage
from sklearn.metrics import classification_report

from src.agent.nodes.triage import llm_triage_node, triage_node


def main() -> None:
    cases = json.loads(Path(__file__).with_name("test_cases.json").read_text(encoding="utf-8"))
    true_labels, keyword_predictions, llm_predictions, llm_predictions_sources, languages = [], [], [], [], []
    llm_only_true, llm_only_pred = [], []
    for case in cases:
        state = {"messages": [HumanMessage(content=case["input"])]}
        keyword_predictions.append(triage_node(state)["intent"])
        llm_response = llm_triage_node(state)
        llm_predictions.append(llm_response["intent"])
        llm_predictions_sources.append(llm_response["triage_source"])
        true_labels.append(case["expected_policy"])
        languages.append(case["expected_language"])
        time.sleep(5)
    print("===== Keyword =====")
    print(classification_report(true_labels, keyword_predictions, zero_division=0))
    print("===== LLM (all cases, fallbacks included) =====")
    print(classification_report(true_labels, llm_predictions, zero_division=0))

    print("===== Fallback count =====")
    print(f"Fallbacks: {llm_predictions_sources.count('keyword')} / {len(llm_predictions_sources)}")

    for true, llm, source in zip(true_labels, llm_predictions, llm_predictions_sources):
        if source == "llm":
            llm_only_true.append(true)
            llm_only_pred.append(llm)
    print("===== LLM only (fallbacks removed) =====")
    if llm_only_true:
        print(classification_report(llm_only_true, llm_only_pred, zero_division=0))
    else:
        print("No LLM answers: every case fell back to keywords.")

    print("===== Intent accuracy per language =====")
    for language in ["en", "ar", "mixed"]:
        total, keyword_correct, llm_correct = 0, 0, 0
        for true, kw, llm, lang in zip(true_labels, keyword_predictions, llm_predictions, languages):
            if lang != language:
                continue
            total += 1
            if kw == true:
                keyword_correct += 1
            if llm == true:
                llm_correct += 1
        if total > 0:
            print(
                f"{language}: keyword {keyword_correct / total:.2f} | "
                f"llm {llm_correct / total:.2f} (n={total})"
            )


if __name__ == "__main__":
    main()
