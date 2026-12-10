"""Local owner authentication with domain-separated signed capabilities."""

import base64
import hmac
import time

from app.core.config import Settings

OWNER_COOKIE = "cv_owner"
SESSION_SECONDS = 8 * 3600


def sign(scope, value):
    secret = Settings().local_owner_key.get_secret_value()
    if len(secret) < 32:
        return ""
    payload = (scope + ":" + value).encode()
    return (
        base64.urlsafe_b64encode(hmac.digest(secret.encode(), payload, "sha256"))
        .decode()
        .rstrip("=")
    )


def owner_session():
    expiry = str(int(time.time()) + SESSION_SECONDS)
    return expiry + "." + sign("session", expiry)


def owner_authorized(request):
    token = request.cookies.get(OWNER_COOKIE, "")
    expiry, _, received = token.partition(".")
    if (
        not expiry.isascii()
        or not expiry.isdecimal()
        or len(expiry) > 12
        or len(received) != 43
        or not received.isascii()
    ):
        return False
    expected = sign("session", expiry)
    return int(expiry) >= time.time() and bool(expected) and hmac.compare_digest(expected, received)


def run_token(run_id):
    return sign("investigation", str(run_id))
