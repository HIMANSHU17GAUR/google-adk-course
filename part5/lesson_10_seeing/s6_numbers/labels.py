"""How many numbers do we store? It depends on the labels."""

from evening import evening

SETS = [
    ["tool"],
    ["tool", "hotel"],
    ["tool", "hotel", "outcome"],
    ["tool", "hotel", "outcome", "chat"],
]


def groups(lines, labels):
    """Every new combination of labels is one more number."""
    return {tuple(line[name] for name in labels) for line in lines}


if __name__ == "__main__":
    tools = [line for line in evening() if "tool" in line]
    print(f"generated data; {len(tools):,} tool calls")
    print(f"{'labels':<32}time series")
    for labels in SETS:
        count = len(groups(tools, labels))
        print(f"{', '.join(labels):<32}{count:>11,}")
