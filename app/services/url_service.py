
import ipaddress
import socket

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


MAX_PAGE_SIZE = 5 * 1024 * 1024


def validate_public_url(url: str):
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are supported")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid URL")

    if parsed.port not in (None, 80, 443):
        raise ValueError("Unsupported URL port")

    hostname = parsed.hostname.lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local URLs are not allowed")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or local network URLs are not allowed"
                )

    except socket.gaierror:
        raise ValueError("Could not resolve website hostname")

    return parsed


def extract_url_text(url: str) -> str:
    validate_public_url(url)

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; DocumentRAGBot/1.0)"
    }

    with requests.get(
        url,
        headers=headers,
        timeout=(5, 15),
        stream=True,
        allow_redirects=False
    ) as response:

        if response.is_redirect:
            raise ValueError("Website redirects are not supported")

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in content_type:
            raise ValueError("URL must point to an HTML page")

        content_length = response.headers.get("Content-Length")

        if content_length and int(content_length) > MAX_PAGE_SIZE:
            raise ValueError("Website page exceeds the 5 MB limit")

        content = bytearray()

        for chunk in response.iter_content(chunk_size=8192):
            content.extend(chunk)

            if len(content) > MAX_PAGE_SIZE:
                raise ValueError("Website page exceeds the 5 MB limit")

    # Decode bytes before passing content to BeautifulSoup.
    html_content = bytes(content).decode("utf-8", errors="replace")

    soup = BeautifulSoup(html_content, "html.parser")

    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "svg"
    ]):
        element.decompose()

    return soup.get_text(separator="\n", strip=True)
