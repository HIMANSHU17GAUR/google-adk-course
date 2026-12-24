from google.adk.cli.utils.service_factory import (
    create_session_service_from_options as create)

print(type(create(base_dir="agents")).__name__)
