"""
Unit tests for Client retry and exponential backoff behaviour.
"""

from email.utils import formatdate
import io
import time
from unittest.mock import MagicMock, patch

import httpx
import pytest

from fintoc.client import Client
from fintoc.core import Fintoc


def _make_response(status_code, json_body=None, headers=None, url="https://test.com/v1/test"):
    request = httpx.Request("GET", url)
    return httpx.Response(
        status_code=status_code,
        json=json_body if json_body is not None else {},
        headers=headers,
        request=request,
    )


class TestClientRetries:
    def setup_method(self):
        self.base_url = "https://test.com"
        self.api_key = "super_secret_api_key"
        self.api_version = None
        self.user_agent = "fintoc-python/test"

    def _create_client(self, max_retries=0, retry_delay=0.5, max_retry_delay=60.0):
        return Client(
            self.base_url,
            self.api_key,
            self.api_version,
            self.user_agent,
            max_retries=max_retries,
            retry_delay=retry_delay,
            max_retry_delay=max_retry_delay,
        )

    @patch("fintoc.client.time.sleep")
    def test_default_max_retries_is_zero_no_retry_on_503(self, mock_sleep, monkeypatch):
        client = self._create_client()
        mock_send = MagicMock(return_value=_make_response(503))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError):
            client.request("/v1/movements")

        assert mock_send.call_count == 1
        mock_sleep.assert_not_called()

    @patch("fintoc.client.time.sleep")
    def test_retry_succeeds_after_transient_503_errors(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=3, retry_delay=0.5)
        responses = [
            _make_response(503),
            _make_response(503),
            _make_response(200, json_body={"id": "mov_123", "amount": 1000}),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        data = client.request("/v1/movements/mov_123")

        assert data == {"id": "mov_123", "amount": 1000}
        assert mock_send.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [0.5, 1.0]

    @patch("fintoc.client.time.sleep")
    def test_retry_exhausted_raises_http_status_error(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=2, retry_delay=0.25)
        mock_send = MagicMock(return_value=_make_response(502))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            client.request("/v1/movements")

        assert exc_info.value.response.status_code == 502
        assert mock_send.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [0.25, 0.5]

    @patch("fintoc.client.time.sleep")
    def test_retry_429_respects_retry_after_header(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=2, retry_delay=0.5)
        responses = [
            _make_response(429, headers={"Retry-After": "3"}),
            _make_response(200, json_body={"status": "ok"}),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        data = client.request("/v1/accounts")

        assert data == {"status": "ok"}
        assert mock_send.call_count == 2
        mock_sleep.assert_called_once_with(3.0)

    @patch("fintoc.client.time.sleep")
    def test_retry_429_invalid_retry_after_falls_back_to_backoff(
        self, mock_sleep, monkeypatch
    ):
        client = self._create_client(max_retries=2, retry_delay=0.5)
        responses = [
            _make_response(429, headers={"Retry-After": "not-a-number"}),
            _make_response(200, json_body={"status": "ok"}),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        data = client.request("/v1/accounts")

        assert data == {"status": "ok"}
        mock_sleep.assert_called_once_with(0.5)

    @patch("fintoc.client.time.sleep")
    def test_retry_recovers_from_network_timeouts(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=3, retry_delay=0.5)
        responses = [
            httpx.ReadTimeout("read timed out"),
            httpx.ConnectError("connection reset"),
            _make_response(200, json_body={"recovered": True}),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        data = client.request("/v1/links")

        assert data == {"recovered": True}
        assert mock_send.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [0.5, 1.0]

    @patch("fintoc.client.time.sleep")
    def test_retry_exhausted_on_network_error_reraises(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=2, retry_delay=0.5)
        mock_send = MagicMock(side_effect=httpx.ConnectTimeout("connect timed out"))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.ConnectTimeout):
            client.request("/v1/links")

        assert mock_send.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [0.5, 1.0]

    @pytest.mark.parametrize("status_code", [400, 401, 403, 404, 422])
    @patch("fintoc.client.time.sleep")
    def test_no_retry_on_non_retryable_client_errors(
        self, mock_sleep, status_code, monkeypatch
    ):
        client = self._create_client(max_retries=3, retry_delay=0.5)
        mock_send = MagicMock(return_value=_make_response(status_code))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError):
            client.request("/v1/charges")

        assert mock_send.call_count == 1
        mock_sleep.assert_not_called()

    @patch("fintoc.client.time.sleep")
    def test_post_request_preserves_idempotency_key_across_retries(
        self, mock_sleep, monkeypatch
    ):
        client = self._create_client(max_retries=2, retry_delay=0.1)
        captured_keys = []

        def fake_send(request):
            captured_keys.append(request.headers.get("Idempotency-Key"))
            if len(captured_keys) < 2:
                return _make_response(503)
            return _make_response(200, json_body={"id": "tr_123"})

        monkeypatch.setattr(client._client, "send", fake_send)

        data = client.request("/v2/transfers", method="post", json={"amount": 5000})

        assert data == {"id": "tr_123"}
        assert len(captured_keys) == 2
        assert captured_keys[0] is not None
        assert captured_keys[0] == captured_keys[1]

    @patch("fintoc.client.time.sleep")
    def test_retry_429_exceeding_max_retry_delay_returns_without_sleeping(
        self, mock_sleep, monkeypatch
    ):
        client = self._create_client(max_retries=3, retry_delay=0.5, max_retry_delay=10.0)
        mock_send = MagicMock(return_value=_make_response(429, headers={"Retry-After": "3600"}))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            client.request("/v1/accounts")

        assert exc_info.value.response.status_code == 429
        assert mock_send.call_count == 1
        mock_sleep.assert_not_called()

    @pytest.mark.parametrize("header_value", ["inf", "-inf", "nan"])
    @patch("fintoc.client.time.sleep")
    def test_retry_429_non_finite_retry_after_returns_without_sleeping(
        self, mock_sleep, header_value, monkeypatch
    ):
        client = self._create_client(max_retries=3, retry_delay=0.5, max_retry_delay=10.0)
        mock_send = MagicMock(
            return_value=_make_response(429, headers={"Retry-After": header_value})
        )
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            client.request("/v1/accounts")

        assert exc_info.value.response.status_code == 429
        assert mock_send.call_count == 1
        mock_sleep.assert_not_called()

    @patch("fintoc.client.time.sleep")
    def test_retry_429_http_date_retry_after_is_parsed(self, mock_sleep, monkeypatch):
        fixed_now = 1_700_000_000.0
        retry_date = formatdate(fixed_now + 5.0, usegmt=True)
        monkeypatch.setattr(time, "time", lambda: fixed_now)

        client = self._create_client(max_retries=2, retry_delay=0.5, max_retry_delay=60.0)
        responses = [
            _make_response(429, headers={"Retry-After": retry_date}),
            _make_response(200, json_body={"status": "ok"}),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        data = client.request("/v1/accounts")

        assert data == {"status": "ok"}
        assert mock_send.call_count == 2
        mock_sleep.assert_called_once_with(5.0)

    @patch("fintoc.client.time.sleep")
    def test_paginated_request_retries_transient_503_on_subsequent_page(
        self, mock_sleep, monkeypatch
    ):
        client = self._create_client(max_retries=2, retry_delay=0.5)
        responses = [
            _make_response(
                200,
                json_body=[{"id": "mov_1"}],
                headers={"link": '<https://test.com/v1/movements?page=2>; rel="next"'},
            ),
            _make_response(503),
            _make_response(200, json_body=[{"id": "mov_2"}]),
        ]
        mock_send = MagicMock(side_effect=responses)
        monkeypatch.setattr(client._client, "send", mock_send)

        items = list(client.request("/v1/movements", paginated=True))

        assert items == [{"id": "mov_1"}, {"id": "mov_2"}]
        assert mock_send.call_count == 3
        mock_sleep.assert_called_once_with(0.5)

    @patch("fintoc.client.time.sleep")
    def test_multipart_file_upload_is_not_retried(self, mock_sleep, monkeypatch):
        client = self._create_client(max_retries=3, retry_delay=0.5)
        mock_send = MagicMock(return_value=_make_response(503))
        monkeypatch.setattr(client._client, "send", mock_send)

        with pytest.raises(httpx.HTTPStatusError):
            client.request(
                "/v1/uploads",
                method="post",
                files={"file": ("doc.pdf", io.BytesIO(b"pdf-bytes"), "application/pdf")},
            )

        assert mock_send.call_count == 1
        mock_sleep.assert_not_called()

    def test_client_extend_preserves_and_overrides_retry_settings(self):
        client = self._create_client(max_retries=3, retry_delay=1.0, max_retry_delay=30.0)
        extended = client.extend(base_url="https://other.com")
        assert extended.max_retries == 3
        assert extended.retry_delay == 1.0
        assert extended.max_retry_delay == 30.0

        overridden = client.extend(max_retries=0, retry_delay=0.2, max_retry_delay=5.0)
        assert overridden.max_retries == 0
        assert overridden.retry_delay == 0.2
        assert overridden.max_retry_delay == 5.0

    def test_fintoc_core_forwards_retry_configuration(self):
        fintoc_sdk = Fintoc(
            "sk_test_123", max_retries=3, retry_delay=0.75, max_retry_delay=15.0
        )
        assert fintoc_sdk._client.max_retries == 3
        assert fintoc_sdk._client.retry_delay == 0.75
        assert fintoc_sdk._client.max_retry_delay == 15.0
