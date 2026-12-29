"""The same helper for the web page of ADK. After each answer, the new pages go into the notebook."""

from google.adk.apps import App
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin

from agents.garden_helper.shop import helper


async def write_notebook(callback_context) -> None:
    done = callback_context.state.get("pages", 0)
    events = callback_context.session.events
    await callback_context.add_events_to_memory(events=events[done:])
    callback_context.state["pages"] = len(events)


root_agent = helper.clone(update={"name": "garden_web", "after_agent_callback": write_notebook})
app = App(name="garden_web", root_agent=root_agent, plugins=[SaveFilesAsArtifactsPlugin()])
