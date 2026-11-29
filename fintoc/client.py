"""
Module to house the Client object of the Fintoc Python SDK.
"""

import math
import time
import urllib
import uuid
from email.utils import mktime_tz, parsedate_tz
from json.decoder import JSONDecodeError

import httpx

from fintoc.jws import JWSSignature
from fintoc.paginator import paginate


class Client:
    """Encapsulates the client behaviour and methods."""

    _client = httpx.Client()
    RETRY_STATUS_CODES = {429, 502, 503, 504}
    RETRY_EXCEPTIONS = (
        httpx.ConnectError,
        httpx.ConnectTimeout,
        httpx.ReadTimeout,
        httpx.WriteTimeout,
    )
    DEFAULT_MAX_RETRY_DELAY = 60.0

    def __init__(
        self,
        base_url,
        api_key,
        api_version,
        user_agent,
        jws_private_key=None,
        params={},
        max_retries=0,
        retry_delay=0.5,
        max_retry_delay=DEFAULT_MAX_RETRY_DELAY,
    ):
        self.base_url = base_url
        self.api_key = api_key
        self.user_agent = user_agent
        self.params = params
        self.api_version = api_version
        self.headers = self._get_static_headers()
        self.__jws = JWSSignature(jws_private_key) if jws_private_key else None
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.max_retry_delay = max_retry_delay

    def _get_static_headers(self):
        """Return the headers that do not change per request."""
        headers = {
            "Authorization": self.api_key,
            "User-Agent": self.user_agent,
        }

        if self.api_version is not None:
            headers["Fintoc-Version"] = self.api_version

        return headers

    def _get_base_headers(self, method, idempotency_key=None):
        headers = dict(self.headers)

        if method.lower() == "post":
            headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())

        return headers

    def _build_jws_header(self, method, raw_body=None):
        if self.__jws and raw_body and method.lower() in ["post", "put", "patch"]:
            jws_header = self.__jws.generate_header(raw_body)
            return {"Fintoc-JWS-Signature": jws_header}

        return {}

    def _build_request(
        self, method, url, params, headers, json=None, files=None, data=None
    ):
        if files is not None:
            # Multipart uploads: let httpx set the multipart Content-Type and
            # boundary automatically. Multipart bodies are not utf-8-safe, so
            # JWS signing is skipped for these requests.
            return httpx.Request(
                method, url, headers=headers, params=params, files=files, data=data
            )

        request = httpx.Request(method, url, headers=headers, params=params, json=json)

        request.headers.update(
            self._build_jws_header(method, request.content.decode("utf-8"))
        )
        return request

    @staticmethod
    def _parse_retry_after(retry_after):
        """Parse Retry-After header as seconds or HTTP-date."""
        try:
            seconds = float(retry_after)
            if not math.isfinite(seconds):
                return float("inf")
            return max(seconds, 0.0)
        except ValueError:
            retry_at = parsedate_tz(retry_after)
            if retry_at is not None:
                try:
                    delta = mktime_tz(retry_at) - time.time()
                    if not math.isfinite(delta):
                        return float("inf")
                    return max(delta, 0.0)
                except (ValueError, OverflowError):
                    return float("inf")
        return None

    def _calculate_backoff(self, attempt, response=None):
        """Calculate wait time in seconds before the next retry attempt."""
        if response is not None and getattr(response, "status_code", None) == 429:
            retry_after = response.headers.get("retry-after")
            if retry_after:
                parsed = self._parse_retry_after(retry_after)
                if parsed is not None:
                    return parsed
        return self.retry_delay * (2**attempt)

    def _send_with_retries(self, request):
        """Send an httpx.Request with configurable retry, backoff, and wait budget."""
        attempt = 0
        remaining_budget = max(self.max_retry_delay, 0.0)
        while True:
            try:
                response = self._client.send(request)
                if (
                    attempt < self.max_retries
                    and getattr(response, "status_code", None)
                    in self.RETRY_STATUS_CODES
                ):
                    sleep_seconds = self._calculate_backoff(attempt, response)
                    if (
                        not math.isfinite(sleep_seconds)
                        or sleep_seconds > remaining_budget
                    ):
                        return response
                    time.sleep(sleep_seconds)
                    remaining_budget -= sleep_seconds
                    attempt += 1
                    continue
                return response
            except self.RETRY_EXCEPTIONS:
                if attempt < self.max_retries:
                    sleep_seconds = self._calculate_backoff(attempt)
                    if (
                        not math.isfinite(sleep_seconds)
                        or sleep_seconds > remaining_budget
                    ):
                        raise
                    time.sleep(sleep_seconds)
                    remaining_budget -= sleep_seconds
                    attempt += 1
                    continue
                raise

    def request(
        self,
        path,
        paginated=False,
        method="get",
        params=None,
        json=None,
        files=None,
        data=None,
        idempotency_key=None,
    ):
        """
        Uses the internal httpx client to make a simple or paginated request.
        """
        url = (
            path
            if urllib.parse.urlparse(path).scheme
            else f"{self.base_url}/{path.lstrip('/')}"
        )
        headers = self._get_base_headers(method, idempotency_key=idempotency_key)
        all_params = {**self.params, **params} if params else self.params

        if paginated:
            return paginate(
                self._client,
                url,
                params=all_params,
                headers=headers,
                send=self._send_with_retries,
            )

        _request = self._build_request(
            method, url, all_params, headers, json, files=files, data=data
        )
        if files is not None:
            response = self._client.send(_request)
        else:
            response = self._send_with_retries(_request)
        response.raise_for_status()
        try:
            return response.json()
        except JSONDecodeError:
            return {}

    def extend(
        self,
        base_url=None,
        api_key=None,
        user_agent=None,
        params=None,
        max_retries=None,
        retry_delay=None,
        max_retry_delay=None,
    ):
        """
        Creates a new instance using the data of the current object,
        overwriting parts of it using the method parameters.
        """
        return Client(
            base_url=base_url or self.base_url,
            api_key=api_key or self.api_key,
            api_version=self.api_version,
            user_agent=user_agent or self.user_agent,
            params={**self.params, **params} if params else self.params,
            max_retries=self.max_retries if max_retries is None else max_retries,
            retry_delay=self.retry_delay if retry_delay is None else retry_delay,
            max_retry_delay=(
                self.max_retry_delay if max_retry_delay is None else max_retry_delay
            ),
        )
