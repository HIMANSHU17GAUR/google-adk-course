"""The metrics that ADK makes by itself, after three answers."""

from keep import numbers, one_answer

SHOW = {  # ADK makes more; these four say the most
    "gen_ai.execute_tool.duration": "seconds",
    "gen_ai.client.operation.duration": "seconds",
    "gen_ai.client.token.usage": "tokens",
    "gen_ai.invoke_agent.inference_calls": "calls",
}
LABELS = (
    "gen_ai.agent.name",
    "gen_ai.tool.name",
    "gen_ai.token.type",
)


def all_metrics():
    for scope in numbers.get_metrics_data().resource_metrics:
        for part in scope.scope_metrics:
            yield from part.metrics


def show():
    print(f"{'metric':<37}{'for':<24}{'times':>5}  average")
    for metric in all_metrics():
        if metric.name not in SHOW:
            continue
        for point in metric.data.data_points:
            facts = point.attributes
            who = " ".join(facts[n] for n in LABELS if n in facts)
            middle = point.sum / point.count
            print(
                f"{metric.name:<37}{who:<24}{point.count:>5}"
                f"{middle:8.2f} {SHOW[metric.name]}"
            )


if __name__ == "__main__":
    for question in (
        "What does a garden-double cost?",
        "Can I bring my dog to Seaview?",
        "Can I talk to a person?",
    ):
        one_answer(question)
    print("stand-in model, 20 times as fast; three answers")
    show()
    names = {metric.name for metric in all_metrics()}
    print(f"ADK made {len(names)} different metrics by itself")
