"""Fail the build if a YAML workflow cannot load.

Run from part2/l13_yaml:  python -m pytest tests
"""
import sys

from google.adk.agents import config_agent_utils

sys.path.insert(0, ".")   # so ticket_yaml.agent imports


def test_ticket_yaml_loads():
    wf = config_agent_utils.from_config(
        "ticket_yaml/root_agent.yaml")
    routes = {e.route for e in wf.graph.edges}
    assert {"billing", "tech", "__DEFAULT__"} <= routes
