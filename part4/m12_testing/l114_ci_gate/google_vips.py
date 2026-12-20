"""Where do Google API names lead from this machine? Resolve a
few names and classify each address: an ordinary public
Google address, the private.googleapis.com range, or the
restricted.googleapis.com range used with VPC-SC.

    python google_vips.py
"""
import ipaddress
import socket

RANGES = {
    "private VIP (Private Google Access)": "199.36.153.8/30",
    "restricted VIP (VPC-SC only)": "199.36.153.4/30",
}
NAMES = ["aiplatform.googleapis.com",
         "us-central1-aiplatform.googleapis.com",
         "secretmanager.googleapis.com",
         "private.googleapis.com",
         "restricted.googleapis.com"]


def classify(address):
    ip = ipaddress.ip_address(address)
    for label, cidr in RANGES.items():
        if ip in ipaddress.ip_network(cidr):
            return label
    return "public Google address"


def addresses(name):
    infos = socket.getaddrinfo(name, 443, socket.AF_INET,
                               socket.SOCK_STREAM)
    return sorted({info[4][0] for info in infos})


def main():
    for name in NAMES:
        found = addresses(name)
        kinds = sorted({classify(a) for a in found})
        print(f"{name}\n  {', '.join(found[:3])}"
              f"{' ...' if len(found) > 3 else ''}\n"
              f"  -> {', '.join(kinds)}")
    print("\nFrom a laptop, API names give public addresses."
          "\nInside a VPC, a private DNS zone points"
          "\n*.googleapis.com at a VIP or a PSC endpoint.")


if __name__ == "__main__":
    main()
