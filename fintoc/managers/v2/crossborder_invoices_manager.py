"""Module to hold the crossborder invoices manager."""

from fintoc.mixins import ManagerMixin
from fintoc.utils import build_file_payload, can_raise_fintoc_error


class CrossborderInvoicesManager(ManagerMixin):
    """Represents a crossborder invoices manager."""

    resource = "crossborder_invoice"
    methods = ["create"]

    @can_raise_fintoc_error
    def _create(
        self, file, idempotency_key=None, **kwargs
    ):  # pylint: disable=arguments-renamed
        """
        Upload the PDF invoice that supports a crossborder transfer, from
        either a path or a binary file-like object.
        """
        return self._upload(
            self._build_path(**kwargs),
            {"file": build_file_payload(file)},
            method="post",
            idempotency_key=idempotency_key,
        )
