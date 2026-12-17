"""
Core module to house the Fintoc object of the Fintoc Python SDK.
"""

from fintoc.client import Client
from fintoc.constants import API_BASE_URL
from fintoc.managers import (
    AccountsManager,
    ChargesManager,
    CheckoutSessionsManager,
    DisputesManager,
    InstitutionsManager,
    InvoicesManager,
    LinkIntentsManager,
    LinksManager,
    OrganizationsManager,
    PaymentIntentsManager,
    PaymentLinksManager,
    PayoutsManager,
    RefreshIntentsManager,
    RefundsManager,
    SubscriptionIntentsManager,
    SubscriptionsManager,
    TaxReturnsManager,
    TaxStatementsManager,
    WebhookEndpointsManager,
)
from fintoc.managers.v2 import AccountNumbersManager
from fintoc.managers.v2 import AccountsManager as AccountsManagerV2
from fintoc.managers.v2 import AccountVerificationsManager
from fintoc.managers.v2 import CheckoutSessionsManager as CheckoutSessionsManagerV2
from fintoc.managers.v2 import (
    CrossborderBeneficiariesManager,
    CrossborderInvoicesManager,
    CrossborderQuotesManager,
    CrossborderTransfersManager,
    CustomersManager,
    EntitiesManager,
    EventsManager,
)
from fintoc.managers.v2 import InvoicesManager as InvoicesManagerV2
from fintoc.managers.v2 import PaymentIntentsManager as PaymentIntentsManagerV2
from fintoc.managers.v2 import (
    PaymentMethodsManager,
    ProductsManager,
    RecipientsManager,
    SetupIntentsManager,
    SimulateManager,
)
from fintoc.managers.v2 import SubscriptionsManager as SubscriptionsManagerV2
from fintoc.managers.v2 import TransferBatchesManager, TransfersManager
from fintoc.version import __version__


# pylint: disable=too-many-instance-attributes
class Fintoc:

    """Encapsulates the core object's behaviour and methods."""

    def __init__(
        self,
        api_key,
        api_version=None,
        jws_private_key=None,
        max_retries=0,
        retry_delay=0.5,
        max_retry_delay=Client.DEFAULT_MAX_RETRY_DELAY,
    ):
        self._client = Client(
            base_url=f"{API_BASE_URL}",
            api_key=api_key,
            api_version=api_version,
            user_agent=f"fintoc-python/{__version__}",
            jws_private_key=jws_private_key,
            max_retries=max_retries,
            retry_delay=retry_delay,
            max_retry_delay=max_retry_delay,
        )
        self.charges = ChargesManager("/v1/charges", self._client)
        self.checkout_sessions = CheckoutSessionsManager(
            "/v1/checkout_sessions", self._client
        )
        self.links = LinksManager("/v1/links", self._client)
        self.payment_intents = PaymentIntentsManager(
            "/v1/payment_intents", self._client
        )
        self.payment_links = PaymentLinksManager("/v1/payment_links", self._client)
        self.refunds = RefundsManager("/v1/refunds", self._client)
        self.subscriptions = SubscriptionsManager("/v1/subscriptions", self._client)
        self.subscription_intents = SubscriptionIntentsManager(
            "/v1/subscription_intents", self._client
        )
        self.webhook_endpoints = WebhookEndpointsManager(
            "/v1/webhook_endpoints", self._client
        )
        self.accounts = AccountsManager("/v1/accounts", self._client)
        self.refresh_intents = RefreshIntentsManager(
            "/v1/refresh_intents", self._client
        )
        self.tax_returns = TaxReturnsManager("/v1/tax_returns", self._client)
        self.invoices = InvoicesManager("/v1/invoices", self._client)
        self.disputes = DisputesManager("/v1/disputes", self._client)
        self.institutions = InstitutionsManager("/v1/institutions", self._client)
        self.link_intents = LinkIntentsManager("/v1/link_intents", self._client)
        self.payouts = PayoutsManager("/v1/payouts", self._client)
        self.tax_statements = TaxStatementsManager("/v1/tax_statements", self._client)
        self.organizations = OrganizationsManager("/v1/organizations", self._client)

        self.v2 = _FintocV2(self._client)


class _FintocV2:
    def __init__(self, client):
        self.transfers = TransfersManager("/v2/transfers", client)
        self.transfer_batches = TransferBatchesManager("/v2/transfer_batches", client)
        self.accounts = AccountsManagerV2("/v2/accounts", client)
        self.account_numbers = AccountNumbersManager("/v2/account_numbers", client)
        self.account_verifications = AccountVerificationsManager(
            "/v2/account_verifications", client
        )
        self.crossborder = _FintocV2Crossborder(client)
        self.customers = CustomersManager("/v2/customers", client)
        self.entities = EntitiesManager("/v2/entities", client)
        self.events = EventsManager("/v2/events", client)
        self.recipients = RecipientsManager("/v2/recipients", client)
        self.simulate = SimulateManager("/v2/simulate", client)
        self.checkout_sessions = CheckoutSessionsManagerV2(
            "/v2/checkout_sessions", client
        )
        self.invoices = InvoicesManagerV2("/v2/invoices", client)
        self.payment_intents = PaymentIntentsManagerV2("/v2/payment_intents", client)
        self.payment_methods = PaymentMethodsManager("/v2/payment_methods", client)
        self.products = ProductsManager("/v2/products", client)
        self.setup_intents = SetupIntentsManager("/v2/setup_intents", client)
        self.subscriptions = SubscriptionsManagerV2("/v2/subscriptions", client)


class _FintocV2Crossborder:
    def __init__(self, client):
        self.quotes = CrossborderQuotesManager("/v2/crossborder/quotes", client)
        self.beneficiaries = CrossborderBeneficiariesManager(
            "/v2/crossborder/beneficiaries", client
        )
        self.transfers = CrossborderTransfersManager(
            "/v2/crossborder/transfers", client
        )
        self.invoices = CrossborderInvoicesManager("/v2/crossborder/invoices", client)
