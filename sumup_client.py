"""Thin wrapper around the SumUp Checkouts API.

Only the two calls Sprint 5 needs: create a hosted checkout, and retrieve
one by id to authoritatively check its status. See docs/project-plan.md
and docs/security/threat-model.md (Sprint 5) for why retrieval is the only
thing ever trusted for payment status — never a webhook payload or a
redirect alone.

Reference: https://developer.sumup.com/api/checkouts
"""

import requests

API_BASE_URL = "https://api.sumup.com"
REQUEST_TIMEOUT_SECONDS = 10


class SumUpError(Exception):
    """Raised when the SumUp API returns an error or is unreachable."""


def _headers(api_key):
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def create_checkout(
    api_key,
    merchant_code,
    checkout_reference,
    amount,
    currency,
    description,
    redirect_url,
    return_url,
):
    """Create a hosted checkout. Returns the parsed JSON response, which
    includes `id`, `status` (PENDING), and `hosted_checkout_url`."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/v0.1/checkouts",
            headers=_headers(api_key),
            json={
                "checkout_reference": checkout_reference,
                "amount": amount,
                "currency": currency,
                "merchant_code": merchant_code,
                "description": description,
                "redirect_url": redirect_url,
                "return_url": return_url,
                "hosted_checkout": {"enabled": True},
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SumUpError(f"Failed to create SumUp checkout: {exc}") from exc
    return response.json()


def get_checkout(api_key, checkout_id):
    """Retrieve a checkout by id. Returns the parsed JSON response, which
    includes the authoritative `status` (PENDING, PAID, FAILED, EXPIRED)."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/v0.1/checkouts/{checkout_id}",
            headers=_headers(api_key),
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SumUpError(f"Failed to retrieve SumUp checkout {checkout_id}: {exc}") from exc
    return response.json()
