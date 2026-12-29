from google.adk.apps import App

from .graph import one_invoice

app = App(name="invoices", root_agent=one_invoice)
