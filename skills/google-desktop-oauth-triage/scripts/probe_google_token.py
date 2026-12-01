#!/usr/bin/env python3
"""Compare reachability of Google's token endpoint with no credentials."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
import shutil
import subprocess
from urllib.parse import urlsplit


TOKEN_URL = "https://oauth2.googleapis.com/token"
CURL_NAME = "curl.exe" if os.name == "nt" else "curl"
PROXY_SCHEMES = {"http", "https", "socks5", "socks5h"}
LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}


def local_proxy(value):
    try:
        proxy = urlsplit(value)
        valid = (
            proxy.scheme in PROXY_SCHEMES
            and proxy.hostname in LOOPBACK_HOSTS
            and bool(proxy.port)
            and proxy.username is None
            and proxy.password is None
            and proxy.path in ("", "/")
            and not proxy.query
            and not proxy.fragment
        )
    except ValueError:
        valid = False
    if not valid:
        raise argparse.ArgumentTypeError(
            "Use a loopback HTTP(S) or SOCKS5 proxy with a port and no credentials."
        )
    return value


def probe(curl, route, proxy=None):
    proxy_flags = ["--proxy", proxy, "--noproxy", ""] if proxy else ["--noproxy", "*"]
    command = [
        curl,
        "--disable",
        "--silent",
        "--connect-timeout", "5",
        "--max-time", "8",
        "--output", os.devnull,
        "--write-out", "http=%{http_code} proxy_connect=%{http_connect} connect=%{time_connect}s "
        "tls=%{time_appconnect}s total=%{time_total}s",
        "--data", "grant_type=authorization_code",
        *proxy_flags,
        TOKEN_URL,
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    return f"{route}: {result.stdout} curl_exit={result.returncode}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proxy", type=local_proxy, help="Verified local proxy URL")
    args = parser.parse_args()
    curl = shutil.which(CURL_NAME)
    if not curl:
        parser.error(f"{CURL_NAME} is required")

    routes = [("No explicit proxy (system routing applies)", None)]
    if args.proxy:
        routes.append(("Explicit loopback proxy", args.proxy))

    with ThreadPoolExecutor(max_workers=len(routes)) as executor:
        results = [executor.submit(probe, curl, route, proxy) for route, proxy in routes]
        for result in results:
            print(result.result())
    print("HTTP 400 is expected for this credential-free request.")


if __name__ == "__main__":
    main()
