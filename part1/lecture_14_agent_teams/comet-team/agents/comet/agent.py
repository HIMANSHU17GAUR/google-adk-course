from google.adk.apps import App

from .finished import Alarm, front_desk

root_agent = front_desk
app = App(name="comet", root_agent=root_agent, plugins=[Alarm("alarm")])
