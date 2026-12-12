"""Best-effort push notifications via ntfy (https://ntfy.sh or self-hosted).

Reads the target from the NTFY_URL environment variable. If unset, every call
is a silent no-op — this feature is entirely optional and must never affect
polling or request handling if the server is slow/unreachable/misconfigured.

If NTFY_TOKEN is also set (a write-only ntfy access token), it is sent as an
``Authorization: Bearer`` header. The token is never put in the URL and never
logged; failures are logged by exception type only.
"""

from __future__ import annotations

import logging
import os
import urllib.request

logger = logging.getLogger(__name__)

_TIMEOUT = 5.0


def notify(title: str, message: str, priority: str = "4", tags: str = "warning") -> None:
    """POST a notification to NTFY_URL. No-ops if unset; never raises."""
    url = os.environ.get("NTFY_URL")
    if not url:
        return
    try:
        headers = {"Title": title, "Priority": priority, "Tags": tags}
        token = os.environ.get("NTFY_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(url, data=message.encode(), headers=headers)
        urllib.request.urlopen(req, timeout=_TIMEOUT)
    except Exception as exc:
        # Log only the exception type: str(exc) / the request could carry
        # header values, and the token must never reach the logs.
        logger.warning("ntfy notification failed (%s)", type(exc).__name__)
