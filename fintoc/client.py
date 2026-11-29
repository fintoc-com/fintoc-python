"""
Module to house the Client object of the Fintoc Python SDK.
"""

import time
import urllib
import uuid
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

    def _calculate_backoff(self, attempt, response=None):
        """Calculate wait time in seconds before the next retry attempt."""
        if response is not None and getattr(response, "status_code", None) == 429:
            retry_after = response.headers.get("retry-after")
            if retry_after:
                try:
                    return max(float(retry_after), 0.0)
                except ValueError:
                    pass
        return self.retry_delay * (2**attempt)

    def _send_with_retries(self, request):
        """Send an httpx.Request with configurable retry and exponential backoff."""
        attempt = 0
        while True:
            try:
                response = self._client.send(request)
                if (
                    attempt < self.max_retries
                    and getattr(response, "status_code", None)
                    in self.RETRY_STATUS_CODES
                ):
                    time.sleep(self._calculate_backoff(attempt, response))
                    attempt += 1
                    continue
                return response
            except self.RETRY_EXCEPTIONS:
                if attempt < self.max_retries:
                    time.sleep(self._calculate_backoff(attempt))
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
            )

        _request = self._build_request(
            method, url, all_params, headers, json, files=files, data=data
        )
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
        )
