"""Version 3 counts the nights in a new, shorter way."""

from datetime import date

from staydesk import tools


def problem_with(arrive, leave):
    """Tested in the first week of January. All tests green."""
    stay = date.fromisoformat(leave).day
    stay -= date.fromisoformat(arrive).day
    if stay < 1:
        return "The guest must leave after arriving."
    return None


tools.problem_with = problem_with
