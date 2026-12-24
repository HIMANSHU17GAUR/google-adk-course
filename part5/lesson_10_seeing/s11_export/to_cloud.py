"""The same evidence, but to Google Cloud. For your own server.

Not run in the video: it needs a project, two roles and the
Telemetry API. (adk web and api_server: --otel_to_cloud)
"""

from google.adk.telemetry import google_cloud
from google.adk.telemetry.setup import maybe_set_otel_providers


def start(project):
    """Call it once, before the first answer."""
    to_google = google_cloud.get_gcp_exporters(
        enable_cloud_tracing=True,  # Cloud Trace
        enable_cloud_metrics=True,  # Cloud Monitoring
        enable_cloud_logging=True,  # Cloud Logging
    )
    maybe_set_otel_providers(
        [to_google],
        otel_resource=google_cloud.get_gcp_resource(project),
    )
