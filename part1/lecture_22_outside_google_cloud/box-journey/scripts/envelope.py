"""A company that opens every envelope: it signs all pages with its own certificate.
python -m scripts.envelope   makes the certificate of the company, and starts a page with it, on port 8443"""

import datetime
import ssl
from http.server import BaseHTTPRequestHandler, HTTPServer
from ipaddress import ip_address
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


def paper(name, issuer=None, issuer_key=None):
    key, now = ec.generate_private_key(ec.SECP256R1()), datetime.datetime.now(datetime.UTC)
    me = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, name)])
    names = x509.SubjectAlternativeName([x509.DNSName("localhost"), x509.IPAddress(ip_address("127.0.0.1"))])
    b = x509.CertificateBuilder().subject_name(me).issuer_name(issuer.subject if issuer else me)
    b = b.public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now)
    b = b.not_valid_after(now + datetime.timedelta(days=30)).add_extension(names, False)
    b = b.add_extension(x509.BasicConstraints(ca=issuer is None, path_length=None), True)
    usage = dict.fromkeys(["content_commitment", "key_encipherment", "data_encipherment", "key_agreement"], False)
    usage |= dict.fromkeys(["encipher_only", "decipher_only"], False)
    b = b.add_extension(x509.KeyUsage(True, key_cert_sign=not issuer, crl_sign=not issuer, **usage), True)
    b = b.add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
    above = (issuer_key or key).public_key()
    b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(above), False)
    return b.sign(issuer_key or key, hashes.SHA256()), key


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"hello from the gate of the company")

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    pem = serialization.Encoding.PEM
    company, company_key = paper("Blue Basket Company CA")
    page, page_key = paper("localhost", company, company_key)
    Path("company-ca.pem").write_bytes(company.public_bytes(pem))
    form = serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    Path("page.pem").write_bytes(page.public_bytes(pem) + page_key.private_bytes(pem, *form))
    server, context = HTTPServer(("localhost", 8443), Page), ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("page.pem")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    print("the page of the company is ready, port 8443", flush=True)
    server.serve_forever()
