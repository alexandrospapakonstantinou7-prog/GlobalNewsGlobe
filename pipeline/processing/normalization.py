"""Conservative URL normalization and deterministic article identifiers."""

import hashlib
from urllib.parse import unquote_plus, urlsplit, urlunsplit

TRACKING_PARAMETERS = frozenset({"gclid", "fbclid"})


def normalize_url(original_url: str) -> str:
    if not isinstance(original_url, str) or not original_url:
        raise ValueError("URL must be a non-empty string")
    try:
        parsed = urlsplit(original_url)
    except ValueError as error:
        raise ValueError("URL is invalid") from error
    if not parsed.scheme or not parsed.hostname:
        raise ValueError("URL must have a scheme and hostname")
    original_scheme = original_url.partition(":")[0]
    scheme = (
        original_scheme.lower() if original_scheme.lower() in {"http", "https"} else original_scheme
    )

    netloc = parsed.netloc
    userinfo, separator, host_port = netloc.rpartition("@")
    if not separator:
        host_port = netloc

    port_suffix = ""
    if host_port.startswith("["):
        closing_bracket = host_port.find("]")
        if closing_bracket == -1:
            raise ValueError("URL contains an invalid IPv6 hostname")
        hostname = host_port[1:closing_bracket].lower()
        remainder = host_port[closing_bracket + 1 :]
        if remainder:
            if not remainder.startswith(":") or not remainder[1:].isdigit():
                raise ValueError("URL contains an invalid port")
            port_suffix = remainder
        normalized_host = f"[{hostname}]"
    else:
        if ":" in host_port:
            if host_port.count(":") > 1:
                raise ValueError("IPv6 hostnames must be enclosed in brackets")
            hostname_part, possible_port = host_port.rsplit(":", 1)
            if not possible_port.isdigit():
                raise ValueError("URL contains an invalid port")
            hostname = hostname_part
            port_suffix = f":{possible_port}"
        else:
            hostname = host_port
        normalized_host = hostname.lower()

    if port_suffix:
        port = int(port_suffix[1:])
        if not 0 <= port <= 65535:
            raise ValueError("URL port must be between 0 and 65535")
        if (parsed.scheme.lower() == "http" and port == 80) or (
            parsed.scheme.lower() == "https" and port == 443
        ):
            port_suffix = ""

    normalized_netloc = f"{userinfo}{separator if separator else ''}{normalized_host}{port_suffix}"
    retained_parameters = []
    for parameter in parsed.query.split("&") if parsed.query else []:
        key = unquote_plus(parameter.partition("=")[0]).lower()
        if key.startswith("utm_") or key in TRACKING_PARAMETERS:
            continue
        retained_parameters.append(parameter)

    return urlunsplit((scheme, normalized_netloc, parsed.path, "&".join(retained_parameters), ""))


def article_id_for_url(original_url: str) -> str:
    normalized_url = normalize_url(original_url)
    digest = hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def normalize_article(article: dict[str, object]) -> dict[str, object]:
    original_url = article["original_url"]
    if not isinstance(original_url, str):
        raise ValueError("original_url must be a string")
    normalized_url = normalize_url(original_url)
    return {
        **article,
        "article_id": f"sha256:{hashlib.sha256(normalized_url.encode('utf-8')).hexdigest()}",
        "normalized_url": normalized_url,
    }
