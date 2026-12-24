"""A very small collector: it takes everything, and counts it.

It has one address for each kind of evidence. A real collector
passes the parts on. This one only keeps them for a moment.
"""

import threading
import time
from http.server import (
    BaseHTTPRequestHandler,
    ThreadingHTTPServer,
)

from opentelemetry.proto.collector.logs.v1 import (
    logs_service_pb2 as logs,
)
from opentelemetry.proto.collector.metrics.v1 import (
    metrics_service_pb2 as metrics,
)
from opentelemetry.proto.collector.trace.v1 import (
    trace_service_pb2 as traces,
)

PORT = 55840
DOORS = {  # address: the form, and where the parts are in it
    "/v1/traces": (
        traces.ExportTraceServiceRequest,
        ("resource_spans", "scope_spans", "spans"),
    ),
    "/v1/metrics": (
        metrics.ExportMetricsServiceRequest,
        ("resource_metrics", "scope_metrics", "metrics"),
    ),
    "/v1/logs": (
        logs.ExportLogsServiceRequest,
        ("resource_logs", "scope_logs", "log_records"),
    ),
}


def parts(path, text):
    """The spans, the metrics or the log records of one visit."""
    form, way = DOORS[path]
    found = [form.FromString(text)]
    for name in way:
        found = [y for x in found for y in getattr(x, name)]
    return found


class Door(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["Content-Length"])
        text = self.rfile.read(size)
        time.sleep(self.server.seconds)  # the way needs time, too
        self.server.visits.append((self.path, text))
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *_):
        pass  # no line for each visit


def open_door(seconds=0.0):
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Door)
    server.seconds, server.visits = seconds, []
    threading.Thread(target=server.serve_forever).start()
    return server


def close(server):
    server.shutdown()
    server.server_close()
    return server.visits
