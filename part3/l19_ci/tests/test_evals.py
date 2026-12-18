"""Quality gate: the real model on the eval set."""
import asyncio

import pytest
from google.adk.evaluation import agent_evaluator

EVALSET = "evals/basics.evalset.json"  # + test_config.json


@pytest.mark.eval
def test_support_basics():
    """Fails the build if any case misses its thresholds."""
    evaluator = agent_evaluator.AgentEvaluator
    asyncio.run(evaluator.evaluate(
        agent_module="support",
        eval_dataset_file_path_or_dir=EVALSET,
        num_runs=1,
        print_detailed_results=False,
    ))
