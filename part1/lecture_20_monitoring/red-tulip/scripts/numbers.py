"""The numbers that ADK counts by itself: python -m scripts.numbers "..." """

import asyncio
import sys

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader

from scripts.ask import ask

reader = InMemoryMetricReader()
metrics.set_meter_provider(MeterProvider(metric_readers=[reader]))

for question in sys.argv[1:]:
    print(asyncio.run(ask(question)), "\n")
for resource in reader.get_metrics_data().resource_metrics:
    for scope in resource.scope_metrics:
        for metric in scope.metrics:
            print(metric.name, f"({metric.unit})")
            for p in metric.data.data_points:
                wanted = ("gen_ai.tool.name", "gen_ai.token.type", "error.type")
                more = [str(v) for k, v in p.attributes.items() if k in wanted]
                many = f"count {p.count} sum {p.sum:.2f}" if hasattr(p, "count") else p.value
                print("   ", *more, many)
