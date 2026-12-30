"""A very small place that takes traces: python -m scripts.receiver   (stop it with Ctrl C)"""

from http.server import BaseHTTPRequestHandler, HTTPServer

from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.end_headers()
        if self.path != "/v1/traces":
            return  # logs and metrics come here, too, but we only look at traces
        box = ExportTraceServiceRequest()
        box.ParseFromString(data)
        for resource in box.resource_spans:
            for scope in resource.scope_spans:
                for s in scope.spans:
                    seconds = (s.end_time_unix_nano - s.start_time_unix_nano) / 1e9
                    print(f"{seconds:6.1f} s  {s.name}", flush=True)

    def log_message(self, *_):
        pass


print("I'm waiting for traces on port 4318", flush=True)
HTTPServer(("127.0.0.1", 4318), Receiver).serve_forever()
