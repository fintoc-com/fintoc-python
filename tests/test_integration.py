"""Integration tests for the Fintoc core object."""

import io

import httpx
import pytest

from fintoc.client import Client
from fintoc.core import Fintoc
from fintoc.resources import (
    AccountCertificate,
    Charge,
    CrossborderBeneficiary,
    CrossborderInvoice,
    CrossborderQuote,
    CrossborderTransfer,
    Customer,
    Event,
    Institution,
    Invoice,
    Link,
    LinkIntent,
    MandateDocument,
    Onboarding,
    Organization,
    PaymentEligibility,
    PaymentIntent,
    PaymentMethod,
    PaymentMethodInstallments,
    Payout,
    PayoutItem,
    Product,
    Refund,
    SettlementAccount,
    SetupIntent,
    TaxStatement,
    TransferReceipt,
    VoucherUrl,
)


class TestFintocIntegration:
    """Test class to verify Fintoc core object integration with managers."""

    @pytest.fixture(autouse=True)
    def patch_http_client(self, patch_http_client):
        """Use the mock HTTP client from conftest.py."""
        pass

    def setup_method(self):
        """Set up the test environment."""
        self.api_key = "test_api_key"
        self.fintoc = Fintoc(self.api_key)

    def test_links_list(self):
        """Test that fintoc.links.list() calls the correct URL."""
        links = list(self.fintoc.links.list())

        assert len(links) > 0
        for link in links:
            assert link.method == "get"
            assert link.url == "v1/links"

    def test_links_get(self):
        """Test that fintoc.links.get(link_id) calls the correct URL."""
        link_token = "test_link_token"

        link = self.fintoc.links.get(link_token)

        assert link.method == "get"
        assert link.url == f"v1/links/{link_token}"

    def test_links_update(self):
        """Test that fintoc.links.update() calls the correct URL."""
        link_token = "test_link_token"
        update_data = {"active": False}

        updated_link = self.fintoc.links.update(link_token, **update_data)

        assert updated_link.method == "patch"
        assert updated_link.url == f"v1/links/{link_token}"
        assert updated_link.json.active == update_data["active"]

    def test_links_delete(self):
        """Test that fintoc.links.delete() calls the correct URL."""
        link_id = "test_link_id"

        result = self.fintoc.links.delete(link_id)

        assert result == link_id

    def test_link_accounts_list(self):
        """Test getting accounts from a link."""

        def assert_accounts(accounts):
            assert len(accounts) > 0
            for account in accounts:
                assert account.method == "get"
                assert account.url == "v1/accounts"
                assert account.params.link_token == link_token

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_accounts(list(link.accounts.list()))

        # Test using directly the manager
        assert_accounts(list(self.fintoc.accounts.list(link_token=link_token)))

    def test_link_account_get(self):
        """Test getting a specific account from a link."""

        def assert_account(account):
            assert account.method == "get"
            assert account.params.link_token == link_token
            assert account.url == f"v1/accounts/{account_id}"

        link_token = "test_link_token"
        account_id = "test_account_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        account = link.accounts.get(account_id)
        assert_account(account)

        # Test using directly the manager
        account = self.fintoc.accounts.get(account_id, link_token=link_token)
        assert_account(account)

    def test_account_movements_list(self):
        """Test getting movements from an account."""

        def assert_movements(movements):
            assert len(movements) > 0
            for movement in movements:
                assert movement.method == "get"
                assert movement.url == f"v1/accounts/{account_id}/movements"
                assert movement.params.link_token == link_token

        link_token = "test_link_token"
        account_id = "test_account_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        account = link.accounts.get(account_id)
        assert_movements(list(account.movements.list()))

        # Test using directly the manager
        assert_movements(
            list(
                self.fintoc.accounts.movements.list(
                    account_id=account_id, link_token=link_token
                )
            )
        )

    def test_account_movement_get(self):
        """Test getting a specific movement from an account."""

        def assert_movement(movement):
            assert movement.method == "get"
            assert movement.url == f"v1/accounts/{account_id}/movements/{movement_id}"
            assert movement.params.link_token == link_token

        link_token = "test_link_token"
        account_id = "test_account_id"
        movement_id = "test_movement_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        account = link.accounts.get(account_id)
        movement = account.movements.get(movement_id)
        assert_movement(movement)

        # Test using directly the manager
        movement = self.fintoc.accounts.movements.get(
            movement_id, account_id=account_id, link_token=link_token
        )
        assert_movement(movement)

    def test_link_subscriptions_list(self):
        """Test getting all subscriptions from a link."""

        def assert_subscriptions(subscriptions):
            assert len(subscriptions) > 0
            for subscription in subscriptions:
                assert subscription.method == "get"
                assert subscription.url == "v1/subscriptions"

        link_token = "test_link_token"

        # Test using the resource. This actually should be removed, because
        # subscriptions do not depend on a link.
        link = self.fintoc.links.get(link_token)
        assert_subscriptions(list(link.subscriptions.list()))

        # Test using directly the manager
        assert_subscriptions(list(self.fintoc.subscriptions.list()))

    def test_link_subscription_get(self):
        """Test getting a specific subscription from a link."""

        def assert_subscription(subscription):
            assert subscription.method == "get"
            assert subscription.url == f"v1/subscriptions/{subscription_id}"

        link_token = "test_link_token"
        subscription_id = "test_subscription_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        subscription = link.subscriptions.get(subscription_id)
        assert_subscription(subscription)

        # Test using directly the manager
        subscription = self.fintoc.subscriptions.get(
            subscription_id, link_token=link_token
        )
        assert_subscription(subscription)

    def test_link_tax_returns_list(self):
        """Test getting all tax returns from a link."""

        def assert_tax_returns(tax_returns):
            assert len(tax_returns) > 0
            for tax_return in tax_returns:
                assert tax_return.method == "get"
                assert tax_return.url == "v1/tax_returns"
                assert tax_return.params.link_token == link_token

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_tax_returns(list(link.tax_returns.list()))

        # Test using directly the manager
        assert_tax_returns(list(self.fintoc.tax_returns.list(link_token=link_token)))

    def test_link_tax_return_get(self):
        """Test getting a specific tax return from a link."""

        def assert_tax_return(tax_return):
            assert tax_return.method == "get"
            assert tax_return.url == f"v1/tax_returns/{tax_return_id}"
            assert tax_return.params.link_token == link_token

        link_token = "test_link_token"
        tax_return_id = "test_tax_return_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        tax_return = link.tax_returns.get(tax_return_id)
        assert_tax_return(tax_return)

        # Test using directly the manager
        tax_return = self.fintoc.tax_returns.get(tax_return_id, link_token=link_token)
        assert_tax_return(tax_return)

    def test_link_invoices_list(self):
        """Test getting all invoices from a link."""

        def assert_invoices(invoices):
            assert len(invoices) > 0
            for invoice in invoices:
                assert invoice.method == "get"
                assert invoice.url == "v1/invoices"
                assert invoice.params.link_token == link_token

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_invoices(list(link.invoices.list()))

        # Test using directly the manager
        assert_invoices(list(self.fintoc.invoices.list(link_token=link_token)))

    def test_link_refresh_intents_list(self):
        """Test getting all refresh intents from a link."""

        def assert_refresh_intents(refresh_intents):
            assert len(refresh_intents) > 0
            for refresh_intent in refresh_intents:
                assert refresh_intent.method == "get"
                assert refresh_intent.url == "v1/refresh_intents"
                assert refresh_intent.params.link_token == link_token

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_refresh_intents(list(link.refresh_intents.list()))

        # Test using directly the manager
        assert_refresh_intents(
            list(self.fintoc.refresh_intents.list(link_token=link_token))
        )

    def test_link_refresh_intent_get(self):
        """Test getting a specific refresh intent from a link."""

        def assert_refresh_intent(refresh_intent):
            assert refresh_intent.method == "get"
            assert refresh_intent.url == f"v1/refresh_intents/{refresh_intent_id}"
            assert refresh_intent.params.link_token == link_token

        link_token = "test_link_token"
        refresh_intent_id = "test_refresh_intent_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        refresh_intent = link.refresh_intents.get(refresh_intent_id)
        assert_refresh_intent(refresh_intent)

        # Test using directly the manager
        refresh_intent = self.fintoc.refresh_intents.get(
            refresh_intent_id, link_token=link_token
        )
        assert_refresh_intent(refresh_intent)

    def test_link_refresh_intent_create(self):
        """Test creating a refresh intent for a link."""

        def assert_refresh_intent(refresh_intent):
            assert refresh_intent.method == "post"
            assert refresh_intent.url == "v1/refresh_intents"
            assert refresh_intent.json.refresh_type == "only_last"
            # Check link_token in either params or json
            assert (
                hasattr(refresh_intent.json, "link_token")
                and refresh_intent.json.link_token == link_token
            ) or (
                hasattr(refresh_intent.params, "link_token")
                and refresh_intent.params.link_token == link_token
            )

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        refresh_intent = link.refresh_intents.create(refresh_type="only_last")
        assert_refresh_intent(refresh_intent)

        # Test using directly the manager
        refresh_intent = self.fintoc.refresh_intents.create(
            refresh_type="only_last", link_token=link_token
        )
        assert_refresh_intent(refresh_intent)

    def test_charges_list(self):
        """Test getting all charges."""
        charges = list(self.fintoc.charges.list())

        assert len(charges) > 0
        for charge in charges:
            assert charge.method == "get"
            assert charge.url == "v1/charges"

    def test_charge_get(self):
        """Test getting a specific charge."""
        charge_id = "test_charge_id"

        charge = self.fintoc.charges.get(charge_id)

        assert charge.method == "get"
        assert charge.url == f"v1/charges/{charge_id}"

    def test_charge_create(self):
        """Test creating a charge."""
        charge_data = {
            "amount": 1000,
            "currency": "CLP",
            "payment_method": "bank_transfer",
        }

        charge = self.fintoc.charges.create(**charge_data)

        assert charge.method == "post"
        assert charge.url == "v1/charges"
        assert charge.json.amount == charge_data["amount"]
        assert charge.json.currency == charge_data["currency"]
        assert charge.json.payment_method == charge_data["payment_method"]

    def test_payment_intents_list(self):
        """Test getting all payment intents."""
        payment_intents = list(self.fintoc.payment_intents.list())

        assert len(payment_intents) > 0
        for payment_intent in payment_intents:
            assert payment_intent.method == "get"
            assert payment_intent.url == "v1/payment_intents"

    def test_payment_intent_get(self):
        """Test getting a specific payment intent."""
        payment_intent_id = "test_payment_intent_id"

        payment_intent = self.fintoc.payment_intents.get(payment_intent_id)

        assert payment_intent.method == "get"
        assert payment_intent.url == f"v1/payment_intents/{payment_intent_id}"

    def test_payment_intent_create(self):
        """Test creating a payment intent."""
        payment_intent_data = {
            "amount": 1000,
            "currency": "CLP",
            "payment_type": "bank_transfer",
        }

        payment_intent = self.fintoc.payment_intents.create(**payment_intent_data)

        assert payment_intent.method == "post"
        assert payment_intent.url == "v1/payment_intents"
        assert payment_intent.json.amount == payment_intent_data["amount"]
        assert payment_intent.json.currency == payment_intent_data["currency"]
        assert payment_intent.json.payment_type == payment_intent_data["payment_type"]

    def test_payment_intent_expire(self):
        """Test expiring a payment intent."""
        payment_intent_id = "test_payment_intent_id"

        result = self.fintoc.payment_intents.expire(payment_intent_id)

        assert result.method == "post"
        assert result.url == f"v1/payment_intents/{payment_intent_id}/expire"

    def test_payment_intent_check_eligibility(self):
        """Test checking eligibility for a payment intent."""
        eligibility_data = {
            "amount": 1000,
            "currency": "CLP",
        }

        result = self.fintoc.payment_intents.check_eligibility(**eligibility_data)

        assert result.method == "post"
        assert result.url == "v1/payment_intents/check_eligibility"

    def test_payment_links_list(self):
        """Test getting all payment links."""
        payment_links = list(self.fintoc.payment_links.list())

        assert len(payment_links) > 0
        for payment_link in payment_links:
            assert payment_link.method == "get"
            assert payment_link.url == "v1/payment_links"

    def test_payment_link_get(self):
        """Test getting a specific payment link."""
        payment_link_id = "test_payment_link_id"

        payment_link = self.fintoc.payment_links.get(payment_link_id)

        assert payment_link.method == "get"
        assert payment_link.url == f"v1/payment_links/{payment_link_id}"

    def test_payment_link_create(self):
        """Test creating a payment link."""
        payment_link_data = {
            "amount": 1000,
            "currency": "CLP",
            "description": "Test payment link",
        }

        payment_link = self.fintoc.payment_links.create(**payment_link_data)

        assert payment_link.method == "post"
        assert payment_link.url == "v1/payment_links"
        assert payment_link.json.amount == payment_link_data["amount"]
        assert payment_link.json.currency == payment_link_data["currency"]
        assert payment_link.json.description == payment_link_data["description"]

    def test_payment_link_cancel(self):
        """Test canceling a payment link."""
        payment_link_id = "test_payment_link_id"

        result = self.fintoc.payment_links.cancel(payment_link_id)

        assert result.method == "patch"
        assert result.url == f"v1/payment_links/{payment_link_id}/cancel"

    def test_refund_list(self):
        """Test getting all refunds."""
        refunds = list(self.fintoc.refunds.list())

        assert len(refunds) > 0
        for refund in refunds:
            assert refund.method == "get"
            assert refund.url == "v1/refunds"

    def test_refund_get(self):
        """Test getting a specific refund."""
        refund_id = "test_refund_id"

        refund = self.fintoc.refunds.get(refund_id)

        assert refund.method == "get"
        assert refund.url == f"v1/refunds/{refund_id}"

    def test_refund_create(self):
        """Test creating a refund."""
        refund_data = {
            "resource_type": "payment_intent",
            "resource_id": "pi_30yWq311fOLrAAKkSH1bvODVLGa",
            "amount": 1000,
        }

        refund = self.fintoc.refunds.create(**refund_data)

        assert refund.method == "post"
        assert refund.url == "v1/refunds"
        assert refund.json.resource_type == refund_data["resource_type"]
        assert refund.json.resource_id == refund_data["resource_id"]
        assert refund.json.amount == refund_data["amount"]

    def test_refund_cancel(self):
        """Test canceling a refund."""
        refund_id = "ref_QmbpWzP1HOngN3X7"

        refund = self.fintoc.refunds.cancel(refund_id)

        assert refund.method == "post"
        assert refund.url == f"v1/refunds/{refund_id}/cancel"

    def test_subscription_intents_list(self):
        """Test getting all subscription intents."""
        subscription_intents = list(self.fintoc.subscription_intents.list())

        assert len(subscription_intents) > 0
        for subscription_intent in subscription_intents:
            assert subscription_intent.method == "get"
            assert subscription_intent.url == "v1/subscription_intents"

    def test_subscription_intent_get(self):
        """Test getting a specific subscription intent."""
        subscription_intent_id = "test_subscription_intent_id"

        subscription_intent = self.fintoc.subscription_intents.get(
            subscription_intent_id
        )

        assert subscription_intent.method == "get"
        assert (
            subscription_intent.url
            == f"v1/subscription_intents/{subscription_intent_id}"
        )

    def test_subscription_intent_create(self):
        """Test creating a subscription intent."""
        subscription_intent_data = {"amount": 1000, "currency": "CLP"}

        subscription_intent = self.fintoc.subscription_intents.create(
            **subscription_intent_data
        )

        assert subscription_intent.method == "post"
        assert subscription_intent.url == "v1/subscription_intents"
        assert subscription_intent.json.amount == subscription_intent_data["amount"]
        assert subscription_intent.json.currency == subscription_intent_data["currency"]

    def test_webhook_endpoints_list(self):
        """Test getting all webhook endpoints."""
        webhook_endpoints = list(self.fintoc.webhook_endpoints.list())

        assert len(webhook_endpoints) > 0
        for webhook_endpoint in webhook_endpoints:
            assert webhook_endpoint.method == "get"
            assert webhook_endpoint.url == "v1/webhook_endpoints"

    def test_webhook_endpoint_get(self):
        """Test getting a specific webhook endpoint."""
        webhook_endpoint_id = "test_webhook_endpoint_id"

        webhook_endpoint = self.fintoc.webhook_endpoints.get(webhook_endpoint_id)

        assert webhook_endpoint.method == "get"
        assert webhook_endpoint.url == f"v1/webhook_endpoints/{webhook_endpoint_id}"

    def test_webhook_endpoint_create(self):
        """Test creating a webhook endpoint."""
        webhook_endpoint_data = {
            "url": "https://example.com/webhook",
            "enabled_events": ["movement.created", "link.updated"],
        }

        webhook_endpoint = self.fintoc.webhook_endpoints.create(**webhook_endpoint_data)

        assert webhook_endpoint.method == "post"
        assert webhook_endpoint.url == "v1/webhook_endpoints"
        assert webhook_endpoint.json.url == webhook_endpoint_data["url"]
        assert (
            webhook_endpoint.json.enabled_events
            == webhook_endpoint_data["enabled_events"]
        )

    def test_webhook_endpoint_update(self):
        """Test updating a webhook endpoint."""
        webhook_endpoint_id = "test_webhook_endpoint_id"
        update_data = {
            "enabled_events": [
                "refund.succeeded",
                "link.updated",
                "payment_intent.failed",
            ]
        }

        webhook_endpoint = self.fintoc.webhook_endpoints.update(
            webhook_endpoint_id, **update_data
        )

        assert webhook_endpoint.method == "patch"
        assert webhook_endpoint.url == f"v1/webhook_endpoints/{webhook_endpoint_id}"
        assert webhook_endpoint.json.enabled_events == update_data["enabled_events"]

    def test_webhook_endpoint_delete(self):
        """Test deleting a webhook endpoint."""
        webhook_endpoint_id = "test_webhook_endpoint_id"

        result = self.fintoc.webhook_endpoints.delete(webhook_endpoint_id)

        assert result == webhook_endpoint_id

    def test_webhook_endpoint_test(self):
        """Test sending a test event to a webhook endpoint, and updating it."""
        webhook_endpoint_id = "test_webhook_endpoint_id"
        test_data = {"type": "link.credentials_changed"}

        result = self.fintoc.webhook_endpoints.test(webhook_endpoint_id, **test_data)

        assert result.method == "post"
        assert result.url == f"v1/webhook_endpoints/{webhook_endpoint_id}/test"
        assert result.json.type == test_data["type"]

        result.update(disabled=True)
        assert result.method == "patch"
        assert result.url == f"v1/webhook_endpoints/{result.id}"

    def test_v2_accounts_list(self):
        """Test getting all accounts using v2 API."""
        accounts = list(self.fintoc.v2.accounts.list())

        assert len(accounts) > 0
        for account in accounts:
            assert account.method == "get"
            assert account.url == "v2/accounts"

    def test_v2_account_get(self):
        """Test getting a specific account using v2 API."""
        account_id = "test_account_id"

        account = self.fintoc.v2.accounts.get(account_id)

        assert account.method == "get"
        assert account.url == f"v2/accounts/{account_id}"

    def test_v2_account_create(self):
        """Test creating an account using v2 API."""
        account_data = {"description": "New test account"}

        account = self.fintoc.v2.accounts.create(**account_data)

        assert account.method == "post"
        assert account.url == "v2/accounts"
        assert account.json.description == account_data["description"]

    def test_v2_account_update(self):
        """Test updating an account using v2 API."""
        account_id = "test_account_id"
        update_data = {"description": "Updated test account"}

        account = self.fintoc.v2.accounts.update(account_id, **update_data)

        assert account.method == "patch"
        assert account.url == f"v2/accounts/{account_id}"
        assert account.json.description == update_data["description"]

    def test_v2_account_numbers_list(self):
        """Test getting all account numbers using v2 API."""
        account_id = "test_account_id"
        account_numbers = list(
            self.fintoc.v2.account_numbers.list(account_id=account_id)
        )

        assert len(account_numbers) > 0
        for account_number in account_numbers:
            assert account_number.method == "get"
            assert account_number.url == "v2/account_numbers"
            assert account_number.params.account_id == account_id

    def test_v2_account_number_get(self):
        """Test getting a specific account number using v2 API."""
        account_number_id = "test_account_number_id"

        account_number = self.fintoc.v2.account_numbers.get(account_number_id)

        assert account_number.method == "get"
        assert account_number.url == f"v2/account_numbers/{account_number_id}"

    def test_v2_account_number_create(self):
        """Test creating an account number using v2 API."""
        account_id = "test_account_id"

        description = "Test account number"
        metadata = {"test_key": "test_value"}

        account_number = self.fintoc.v2.account_numbers.create(
            account_id=account_id, description=description, metadata=metadata
        )

        assert account_number.method == "post"
        assert account_number.url == "v2/account_numbers"
        assert account_number.json.description == description
        assert account_number.json.metadata.test_key == metadata["test_key"]
        assert account_number.json.account_id == account_id

    def test_v2_account_number_update(self):
        """Test updating an account number using v2 API."""
        account_number_id = "test_account_number_id"
        metadata = {"test_key": "test_value"}

        account_number = self.fintoc.v2.account_numbers.update(
            account_number_id, metadata=metadata
        )

        assert account_number.method == "patch"
        assert account_number.url == f"v2/account_numbers/{account_number_id}"
        assert account_number.json.metadata.test_key == metadata["test_key"]

    def test_v2_account_number_delete(self):
        """Test deleting an account number using v2 API."""
        account_number_id = "acno_Kasf91034gj1AD"

        result = self.fintoc.v2.account_numbers.delete(account_number_id)

        assert result == account_number_id

    def test_v2_account_verification_list(self):
        """Test getting all account verifications using v2 API."""
        account_verifications = list(self.fintoc.v2.account_verifications.list())

        assert len(account_verifications) > 0
        for account_verification in account_verifications:
            assert account_verification.method == "get"
            assert account_verification.url == "v2/account_verifications"

    def test_v2_account_verification_get(self):
        """Test getting a specific account number using v2 API."""
        account_verification_id = "test_account_verification_id"

        account_verification = self.fintoc.v2.account_verifications.get(
            account_verification_id
        )

        assert account_verification.method == "get"
        assert (
            account_verification.url
            == f"v2/account_verifications/{account_verification_id}"
        )

    def test_v2_account_verification_create(self):
        """Test creating an account number using v2 API."""
        account_number = "123456789"

        account_verification = self.fintoc.v2.account_verifications.create(
            account_number=account_number
        )

        assert account_verification.method == "post"
        assert account_verification.url == "v2/account_verifications"
        assert account_verification.json.account_number == account_number

    def test_v2_customers_list(self):
        """Test getting all customers using v2 API."""
        customers = list(self.fintoc.v2.customers.list())

        assert len(customers) > 0
        for customer in customers:
            assert customer.method == "get"
            assert customer.url == "v2/customers"

    def test_v2_customer_get(self):
        """Test getting a specific customer using v2 API."""
        customer_id = "test_customer_id"

        customer = self.fintoc.v2.customers.get(customer_id)

        assert customer.method == "get"
        assert customer.url == f"v2/customers/{customer_id}"

    def test_v2_customer_create(self):
        """Test creating a customer using v2 API."""
        customer_data = {
            "name": "Test Customer",
            "email": "test@example.com",
        }

        customer = self.fintoc.v2.customers.create(**customer_data)

        assert customer.method == "post"
        assert customer.url == "v2/customers"
        assert customer.json.name == customer_data["name"]
        assert customer.json.email == customer_data["email"]

    def test_v2_customer_update(self):
        """Test replacing the metadata of a customer using v2 API."""
        customer_id = "cus_test_id"
        metadata = {"channel": "digital"}

        customer = self.fintoc.v2.customers.update(customer_id, metadata=metadata)

        assert isinstance(customer, Customer)
        assert customer.method == "patch"
        assert customer.url == f"v2/customers/{customer_id}"
        assert customer.json.metadata.channel == metadata["channel"]

    def test_v2_customer_instance_update(self):
        """Test updating a customer returned by get."""
        customer = self.fintoc.v2.customers.get("cus_test_id")
        customer.id = "cus_test_id"

        customer.update(metadata={"channel": "digital"})

        assert isinstance(customer, Customer)
        assert customer.method == "patch"
        assert customer.url == "v2/customers/cus_test_id"

    def test_v2_entities_list(self):
        """Test getting all entities using v2 API."""
        entities = list(self.fintoc.v2.entities.list())

        assert len(entities) > 0
        for entity in entities:
            assert entity.method == "get"
            assert entity.url == "v2/entities"

    def test_v2_entity_get(self):
        """Test getting a specific entity using v2 API."""
        entity_id = "test_entity_id"

        entity = self.fintoc.v2.entities.get(entity_id)

        assert entity.method == "get"
        assert entity.url == f"v2/entities/{entity_id}"

    def test_v2_entity_create(self):
        """Test creating an entity using v2 API."""
        entity_data = {
            "holder_name": "Test Holder",
            "holder_id": "12345678-9",
        }

        entity = self.fintoc.v2.entities.create(**entity_data)

        assert entity.method == "post"
        assert entity.url == "v2/entities"
        assert entity.json.holder_name == entity_data["holder_name"]
        assert entity.json.holder_id == entity_data["holder_id"]

    def test_v2_transfers_list(self):
        """Test getting all transfers using v2 API."""
        account_id = "test_account_id"
        transfers = list(self.fintoc.v2.transfers.list(account_id=account_id))

        assert len(transfers) > 0
        for transfer in transfers:
            assert transfer.method == "get"
            assert transfer.url == "v2/transfers"
            assert transfer.params.account_id == account_id

    def test_v2_transfer_get(self):
        """Test getting a specific transfer using v2 API."""
        transfer_id = "test_transfer_id"

        transfer = self.fintoc.v2.transfers.get(transfer_id)

        assert transfer.method == "get"
        assert transfer.url == f"v2/transfers/{transfer_id}"

    def test_v2_transfer_create(self):
        """Test creating a transfer using v2 API."""
        account_id = "test_account_id"
        amount = 10000
        currency = "MXN"
        description = "Test transfer"
        metadata = {"test_key": "test_value"}

        transfer = self.fintoc.v2.transfers.create(
            account_id=account_id,
            amount=amount,
            currency=currency,
            description=description,
            metadata=metadata,
        )

        assert transfer.method == "post"
        assert transfer.url == "v2/transfers"
        assert transfer.json.amount == amount
        assert transfer.json.currency == currency
        assert transfer.json.description == description
        assert transfer.json.metadata.test_key == metadata["test_key"]

        idempotency_key_header = getattr(transfer.headers, "idempotency-key")
        assert idempotency_key_header is not None and idempotency_key_header != ""

        idempotency_key = "123456"
        transfer = self.fintoc.v2.transfers.create(
            account_id=account_id,
            amount=amount,
            currency=currency,
            description=description,
            metadata=metadata,
            idempotency_key=idempotency_key,
        )
        idempotency_key_header = getattr(transfer.headers, "idempotency-key")
        assert idempotency_key_header == "123456"

    def test_v2_transfer_batches_list(self):
        """Test getting all transfer batches using v2 API."""
        status = "succeeded"
        since = "2026-01-01"
        until = "2026-02-01"
        transfer_batches = list(
            self.fintoc.v2.transfer_batches.list(
                status=status, since=since, until=until
            )
        )

        assert len(transfer_batches) > 0
        for transfer_batch in transfer_batches:
            assert transfer_batch.method == "get"
            assert transfer_batch.url == "v2/transfer_batches"
            assert transfer_batch.params.status == status
            assert transfer_batch.params.since == since
            assert transfer_batch.params.until == until

    def test_v2_transfer_batch_get(self):
        """Test getting a specific transfer batch using v2 API."""
        transfer_batch_id = "test_transfer_batch_id"

        transfer_batch = self.fintoc.v2.transfer_batches.get(transfer_batch_id)

        assert transfer_batch.method == "get"
        assert transfer_batch.url == f"v2/transfer_batches/{transfer_batch_id}"

    def test_v2_transfer_batch_create(self):
        """Test creating a transfer batch using v2 API."""
        description = "Test transfer batch"
        currency = "MXN"
        transfers = [
            {
                "account_id": "test_account_id",
                "amount": 10000,
                "counterparty": {"account_number": "014180655091438298"},
                "comment": "Test transfer",
                "metadata": {"test_key": "test_value"},
            }
        ]

        transfer_batch = self.fintoc.v2.transfer_batches.create(
            description=description, currency=currency, transfers=transfers
        )

        assert transfer_batch.method == "post"
        assert transfer_batch.url == "v2/transfer_batches"
        assert transfer_batch.json.description == description
        assert transfer_batch.json.currency == currency
        assert transfer_batch.json.transfers[0].amount == transfers[0]["amount"]
        assert transfer_batch.json.transfers[0].account_id == transfers[0]["account_id"]

        idempotency_key_header = getattr(transfer_batch.headers, "idempotency-key")
        assert idempotency_key_header is not None and idempotency_key_header != ""

        idempotency_key = "123456"
        transfer_batch = self.fintoc.v2.transfer_batches.create(
            description=description,
            currency=currency,
            transfers=transfers,
            idempotency_key=idempotency_key,
        )
        idempotency_key_header = getattr(transfer_batch.headers, "idempotency-key")
        assert idempotency_key_header == "123456"

    def test_v2_simulate_receive_transfer(self):
        """Test simulating receiving a transfer using v2 API."""
        account_number_id = "test_account_number_id"
        amount = 10000
        currency = "MXN"

        transfer = self.fintoc.v2.simulate.receive_transfer(
            account_number_id=account_number_id, amount=amount, currency=currency
        )

        assert transfer.method == "post"
        assert transfer.url == "v2/simulate/receive_transfer"
        assert transfer.json.amount == amount
        assert transfer.json.currency == currency
        assert transfer.json.account_number_id == account_number_id

    def test_checkout_session_create(self):
        """Test creating a checkout session."""
        checkout_session_data = {
            "amount": 5000,
            "currency": "CLP",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        }

        checkout_session = self.fintoc.checkout_sessions.create(**checkout_session_data)

        assert checkout_session.method == "post"
        assert checkout_session.url == "v1/checkout_sessions"
        assert checkout_session.json.amount == checkout_session_data["amount"]
        assert checkout_session.json.currency == checkout_session_data["currency"]
        assert checkout_session.json.success_url == checkout_session_data["success_url"]
        assert checkout_session.json.cancel_url == checkout_session_data["cancel_url"]

    def test_checkout_session_get(self):
        """Test getting a specific checkout session."""
        checkout_session_id = "test_checkout_session_id"

        checkout_session = self.fintoc.checkout_sessions.get(checkout_session_id)

        assert checkout_session.method == "get"
        assert checkout_session.url == f"v1/checkout_sessions/{checkout_session_id}"

    def test_checkout_session_expire(self):
        """Test expiring a checkout session."""
        checkout_session_id = "test_checkout_session_id"

        result = self.fintoc.checkout_sessions.expire(checkout_session_id)

        assert result.method == "post"
        assert result.url == f"v1/checkout_sessions/{checkout_session_id}/expire"

    def test_disputes_list(self):
        """Test getting all disputes."""
        disputes = list(self.fintoc.disputes.list())

        assert len(disputes) > 0
        for dispute in disputes:
            assert dispute.method == "get"
            assert dispute.url == "v1/disputes"

    def test_dispute_get(self):
        """Test getting a specific dispute."""
        dispute_id = "test_dispute_id"

        dispute = self.fintoc.disputes.get(dispute_id)

        assert dispute.method == "get"
        assert dispute.url == f"v1/disputes/{dispute_id}"

    def test_dispute_submit_for_review(self):
        """Test submitting a dispute for review."""
        dispute_id = "test_dispute_id"

        result = self.fintoc.disputes.submit_for_review(dispute_id)

        assert result.method == "post"
        assert result.url == f"v1/disputes/{dispute_id}/submit_for_review"

    def test_dispute_document_create(self):
        """Test creating a document for a dispute."""
        dispute_id = "test_dispute_id"

        document = self.fintoc.disputes.documents.create(dispute_id=dispute_id)

        assert document.method == "post"
        assert document.url == f"v1/disputes/{dispute_id}/documents"

    def test_v2_transfer_return(self):
        """Test returning a transfer using v2 API."""
        transfer_id = "test_transfer_id"

        result = self.fintoc.v2.transfers.return_(transfer_id=transfer_id)

        assert result.method == "post"
        assert result.url == "v2/transfers/return"
        assert result.json.transfer_id == transfer_id

    def test_v2_account_movements_list(self):
        """Test getting movements from an account using v2 API."""
        account_id = "test_account_id"
        movements = list(self.fintoc.v2.accounts.movements.list(account_id=account_id))

        assert len(movements) > 0
        for movement in movements:
            assert movement.method == "get"
            assert movement.url == f"v2/accounts/{account_id}/movements"

    def test_v2_account_movement_get(self):
        """Test getting a specific movement from an account using v2 API."""
        account_id = "test_account_id"
        movement_id = "test_movement_id"

        movement = self.fintoc.v2.accounts.movements.get(
            movement_id, account_id=account_id
        )

        assert movement.method == "get"
        assert movement.url == f"v2/accounts/{account_id}/movements/{movement_id}"

    def test_v2_checkout_session_list(self):
        """Test getting all checkout sessions using v2 API."""
        checkout_sessions = list(self.fintoc.v2.checkout_sessions.list())

        assert len(checkout_sessions) > 0
        for checkout_session in checkout_sessions:
            assert checkout_session.method == "get"
            assert checkout_session.url == "v2/checkout_sessions"

    def test_v2_checkout_session_create(self):
        """Test creating a checkout session using v2 API."""
        checkout_session_data = {
            "amount": 5000,
            "currency": "CLP",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        }

        checkout_session = self.fintoc.v2.checkout_sessions.create(
            **checkout_session_data
        )

        assert checkout_session.method == "post"
        assert checkout_session.url == "v2/checkout_sessions"
        assert checkout_session.json.amount == checkout_session_data["amount"]
        assert checkout_session.json.currency == checkout_session_data["currency"]
        assert checkout_session.json.success_url == checkout_session_data["success_url"]
        assert checkout_session.json.cancel_url == checkout_session_data["cancel_url"]

    def test_v2_checkout_session_get(self):
        """Test getting a specific checkout session using v2 API."""
        checkout_session_id = "test_checkout_session_id"

        checkout_session = self.fintoc.v2.checkout_sessions.get(checkout_session_id)

        assert checkout_session.method == "get"
        assert checkout_session.url == f"v2/checkout_sessions/{checkout_session_id}"

    def test_v2_checkout_session_expire(self):
        """Test expiring a checkout session using v2 API."""
        checkout_session_id = "test_checkout_session_id"

        result = self.fintoc.v2.checkout_sessions.expire(checkout_session_id)

        assert result.method == "post"
        assert result.url == f"v2/checkout_sessions/{checkout_session_id}/expire"

    def test_v2_checkout_session_confirm(self):
        """Test confirming a checkout session using v2 API."""
        checkout_session_id = "test_checkout_session_id"

        result = self.fintoc.v2.checkout_sessions.confirm(checkout_session_id)

        assert result.method == "post"
        assert result.url == f"v2/checkout_sessions/{checkout_session_id}/confirm"

    def test_v2_payment_intent_list(self):
        """Test getting all payment intents using v2 API."""
        payment_intents = list(self.fintoc.v2.payment_intents.list())

        assert len(payment_intents) > 0
        for payment_intent in payment_intents:
            assert payment_intent.method == "get"
            assert payment_intent.url == "v2/payment_intents"

    def test_v2_payment_intent_get(self):
        """Test getting a specific payment intent using v2 API."""
        payment_intent_id = "test_payment_intent_id"

        payment_intent = self.fintoc.v2.payment_intents.get(payment_intent_id)

        assert payment_intent.method == "get"
        assert payment_intent.url == f"v2/payment_intents/{payment_intent_id}"

    def test_v2_payment_intent_create(self):
        """Test creating a payment intent using v2 API."""
        payment_intent_data = {
            "amount": 5000,
            "currency": "CLP",
            "success_url": "https://example.com/success",
            "cancel_url": "https://example.com/cancel",
        }

        payment_intent = self.fintoc.v2.payment_intents.create(**payment_intent_data)

        assert payment_intent.method == "post"
        assert payment_intent.url == "v2/payment_intents"
        assert payment_intent.json.amount == payment_intent_data["amount"]
        assert payment_intent.json.currency == payment_intent_data["currency"]
        assert payment_intent.json.success_url == payment_intent_data["success_url"]
        assert payment_intent.json.cancel_url == payment_intent_data["cancel_url"]

    def test_v2_payment_methods_list(self):
        """Test getting all payment methods using v2 API."""
        payment_methods = list(self.fintoc.v2.payment_methods.list())

        assert len(payment_methods) > 0
        for payment_method in payment_methods:
            assert payment_method.method == "get"
            assert payment_method.url == "v2/payment_methods"

    def test_v2_payment_method_get(self):
        """Test getting a specific payment method using v2 API."""
        payment_method_id = "test_payment_method_id"

        payment_method = self.fintoc.v2.payment_methods.get(payment_method_id)

        assert payment_method.method == "get"
        assert payment_method.url == f"v2/payment_methods/{payment_method_id}"

    def test_v2_subscriptions_list(self):
        """Test getting all subscriptions using v2 API."""
        subscriptions = list(self.fintoc.v2.subscriptions.list())

        assert len(subscriptions) > 0
        for subscription in subscriptions:
            assert subscription.method == "get"
            assert subscription.url == "v2/subscriptions"

    def test_v2_subscription_get(self):
        """Test getting a specific subscription using v2 API."""
        subscription_id = "test_subscription_id"

        subscription = self.fintoc.v2.subscriptions.get(subscription_id)

        assert subscription.method == "get"
        assert subscription.url == f"v2/subscriptions/{subscription_id}"

    def test_v2_subscription_cancel(self):
        """Test canceling a subscription, and updating the canceled subscription."""
        subscription_id = "test_subscription_id"

        result = self.fintoc.v2.subscriptions.cancel(subscription_id)

        assert result.method == "post"
        assert result.url == f"v2/subscriptions/{subscription_id}/cancel"

        result.update(metadata={"key": "value"})
        assert result.method == "patch"
        assert result.url == f"v2/subscriptions/{result.id}"

    def test_v2_subscription_create(self):
        """Test creating a subscription using v2 API."""
        subscription_data = {
            "customer": "cus_test_id",
            "items": [{"price": "price_test_id", "quantity": 1}],
        }

        subscription = self.fintoc.v2.subscriptions.create(**subscription_data)

        assert subscription.method == "post"
        assert subscription.url == "v2/subscriptions"
        assert subscription.json.customer == subscription_data["customer"]

    def test_v2_subscription_update(self):
        """Test updating a subscription using v2 API."""
        subscription_id = "test_subscription_id"

        subscription = self.fintoc.v2.subscriptions.update(
            subscription_id, trial_end="2024-12-31T00:00:00Z"
        )

        assert subscription.method == "patch"
        assert subscription.url == f"v2/subscriptions/{subscription_id}"

    def test_v2_subscription_item_create(self):
        """Test creating a subscription item using v2 API."""
        subscription_id = "test_subscription_id"

        item = self.fintoc.v2.subscriptions.items.create(
            subscription_id=subscription_id,
            price_data={"product": "prod_test_id", "amount": 10000, "currency": "CLP"},
            quantity=1,
        )

        assert item.method == "post"
        assert item.url == f"v2/subscriptions/{subscription_id}/items"

    def test_v2_subscription_item_update(self):
        """Test updating a subscription item using v2 API."""
        subscription_id = "test_subscription_id"
        item_id = "si_test_item_id"

        item = self.fintoc.v2.subscriptions.items.update(
            item_id, subscription_id=subscription_id, quantity=3
        )

        assert item.method == "patch"
        assert item.url == f"v2/subscriptions/{subscription_id}/items/{item_id}"

    def test_v2_subscription_item_delete(self):
        """Test deleting a subscription item using v2 API."""
        subscription_id = "test_subscription_id"
        item_id = "si_test_item_id"

        result = self.fintoc.v2.subscriptions.items.delete(
            item_id, subscription_id=subscription_id
        )

        assert result == item_id

    def test_v2_products_list(self):
        """Test getting all products using v2 API."""
        products = list(self.fintoc.v2.products.list())

        assert len(products) > 0
        for product in products:
            assert product.method == "get"
            assert product.url == "v2/products"

    def test_v2_product_get(self):
        """Test getting a specific product using v2 API."""
        product_id = "test_product_id"

        product = self.fintoc.v2.products.get(product_id)

        assert product.method == "get"
        assert product.url == f"v2/products/{product_id}"

    def test_v2_product_create(self):
        """Test creating a product using v2 API."""
        product_data = {
            "name": "Test Product",
            "amount": 10000,
            "currency": "CLP",
        }

        product = self.fintoc.v2.products.create(**product_data)

        assert product.method == "post"
        assert product.url == "v2/products"
        assert product.json.name == product_data["name"]
        assert product.json.amount == product_data["amount"]
        assert product.json.currency == product_data["currency"]

    def test_v2_invoices_list(self):
        """Test getting all invoices using v2 API."""
        invoices = list(self.fintoc.v2.invoices.list())

        assert len(invoices) > 0
        for invoice in invoices:
            assert invoice.method == "get"
            assert invoice.url == "v2/invoices"

    def test_v2_invoice_get(self):
        """Test getting a specific invoice using v2 API."""
        invoice_id = "test_invoice_id"

        invoice = self.fintoc.v2.invoices.get(invoice_id)

        assert invoice.method == "get"
        assert invoice.url == f"v2/invoices/{invoice_id}"

    def test_v2_invoice_add_lines(self):
        """Test adding line items to an invoice, and updating the invoice."""
        invoice_id = "test_invoice_id"
        lines = [
            {
                "amount": 10000,
                "currency": "CLP",
                "period_end": "2024-02-01",
                "period_start": "2024-01-01",
                "quantity": 1,
            }
        ]

        invoice = self.fintoc.v2.invoices.add_lines(invoice_id, lines=lines)

        assert invoice.method == "post"
        assert invoice.url == f"v2/invoices/{invoice_id}/add_lines"

        invoice.update(metadata={"key": "value"})
        assert invoice.method == "patch"
        assert invoice.url == f"v2/invoices/{invoice.id}"

    def test_v2_invoice_remove_lines(self):
        """Test removing line items from an invoice, and updating the invoice."""
        invoice_id = "test_invoice_id"
        lines = ["il_test_line_id"]

        invoice = self.fintoc.v2.invoices.remove_lines(invoice_id, lines=lines)

        assert invoice.method == "post"
        assert invoice.url == f"v2/invoices/{invoice_id}/remove_lines"

        invoice.update(metadata={"key": "value"})
        assert invoice.method == "patch"
        assert invoice.url == f"v2/invoices/{invoice.id}"

    def test_v2_invoice_line_update(self):
        """Test updating an invoice line item using v2 API."""
        invoice_id = "test_invoice_id"
        line_id = "il_test_line_id"

        line = self.fintoc.v2.invoices.lines.update(
            line_id, invoice_id=invoice_id, quantity=2
        )

        assert line.method == "patch"
        assert line.url == f"v2/invoices/{invoice_id}/lines/{line_id}"

    def test_v2_account_statements_list(self):
        """Test getting account statements from an account using v2 API."""
        account_id = "acc_12345"
        account_statements = list(
            self.fintoc.v2.accounts.account_statements.list(account_id=account_id)
        )

        assert len(account_statements) > 0
        for account_statement in account_statements:
            assert account_statement.method == "get"
            assert (
                account_statement.url == f"v2/accounts/{account_id}/account_statements"
            )

    def test_v2_entity_onboardings_list(self):
        """Test getting onboardings from an entity using v2 API."""
        entity_id = "ent_12345"
        onboardings = list(
            self.fintoc.v2.entities.onboardings.list(entity_id=entity_id)
        )

        assert len(onboardings) > 0
        for onboarding in onboardings:
            assert onboarding.method == "get"
            assert onboarding.url == f"v2/entities/{entity_id}/onboardings"

    def test_v2_entity_onboarding_get(self):
        """Test getting a specific onboarding from an entity using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"

        onboarding = self.fintoc.v2.entities.onboardings.get(
            onboarding_id, entity_id=entity_id
        )

        assert onboarding.method == "get"
        assert onboarding.url == f"v2/entities/{entity_id}/onboardings/{onboarding_id}"

    def test_v2_entity_onboarding_create(self):
        """Test creating an onboarding for an entity using v2 API."""
        entity_id = "ent_12345"
        data = {
            "company_information": {"business_activity": "Servicios financieros"},
            "legal_representatives": [{"first_name": "Ada", "last_name": "Lovelace"}],
            "transactional_profile": {"monthly_amount_range": "1_500000"},
            "shareholders": [
                {
                    "type": "natural_person",
                    "name": "Ada",
                    "last_name": "Lovelace",
                    "holder_id": "AAAA010101AAA",
                    "nationality": "mx",
                    "percentage": 100,
                }
            ],
        }

        onboarding = self.fintoc.v2.entities.onboardings.create(
            entity_id=entity_id,
            type="account_holder",
            data=data,
        )

        assert onboarding.method == "post"
        assert onboarding.url == f"v2/entities/{entity_id}/onboardings"
        assert onboarding.json.type == "account_holder"
        assert (
            onboarding.json.data.company_information.business_activity
            == data["company_information"]["business_activity"]
        )
        assert (
            onboarding.json.data.legal_representatives[0].first_name
            == data["legal_representatives"][0]["first_name"]
        )
        assert (
            onboarding.json.data.transactional_profile.monthly_amount_range
            == data["transactional_profile"]["monthly_amount_range"]
        )
        assert (
            onboarding.json.data.shareholders[0].name == data["shareholders"][0]["name"]
        )

    def test_v2_entity_onboarding_submit(self):
        """Test submitting an onboarding for an entity using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"

        result = self.fintoc.v2.entities.onboardings.submit(
            onboarding_id, entity_id=entity_id
        )

        assert result.method == "post"
        assert (
            result.url == f"v2/entities/{entity_id}/onboardings/{onboarding_id}/submit"
        )

    def test_v2_entity_onboarding_upload_document(self, tmp_path):
        """Test uploading a step document for an onboarding using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        slot_key = "company_constitution"
        file_path = tmp_path / "document.pdf"
        file_path.write_bytes(b"%PDF-1.4 test file")

        result = self.fintoc.v2.entities.onboardings.upload_document(
            onboarding_id, slot_key, str(file_path), entity_id=entity_id
        )

        assert result.method == "put"
        assert result.url == (
            f"v2/entities/{entity_id}/onboardings/{onboarding_id}"
            f"/documents/{slot_key}"
        )
        assert getattr(result.headers, "content-type").startswith("multipart/form-data")
        assert result.json.multipart is True

    def test_v2_entity_onboarding_upload_document_file_like(self, tmp_path):
        """Test uploading a step document from a file-like object."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        slot_key = "company_constitution"
        file_path = tmp_path / "document.pdf"
        file_path.write_bytes(b"%PDF-1.4 test file")

        with open(file_path, "rb") as file_obj:
            result = self.fintoc.v2.entities.onboardings.upload_document(
                onboarding_id, slot_key, file_obj, entity_id=entity_id
            )

        assert result.method == "put"
        assert getattr(result.headers, "content-type").startswith("multipart/form-data")

    def test_v2_entity_onboarding_upload_shareholder_document(self, tmp_path):
        """Test uploading a shareholder document for an onboarding using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        shareholder_id = "onbsh_12345"
        file_path = tmp_path / "id.png"
        file_path.write_bytes(b"\x89PNG test file")

        result = self.fintoc.v2.entities.onboardings.upload_shareholder_document(
            onboarding_id, shareholder_id, str(file_path), entity_id=entity_id
        )

        assert result.method == "put"
        assert result.url == (
            f"v2/entities/{entity_id}/onboardings/{onboarding_id}"
            f"/shareholders/{shareholder_id}/document"
        )
        assert getattr(result.headers, "content-type").startswith("multipart/form-data")

    def test_v2_entity_onboarding_upload_legal_representative_document(self, tmp_path):
        """Test uploading a legal representative document using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        legal_representative_id = "onblr_12345"
        slot_key = "identification"
        file_path = tmp_path / "id.pdf"
        file_path.write_bytes(b"%PDF-1.4 test file")

        onboardings = self.fintoc.v2.entities.onboardings
        result = onboardings.upload_legal_representative_document(
            onboarding_id,
            legal_representative_id,
            slot_key,
            str(file_path),
            entity_id=entity_id,
        )

        assert result.method == "put"
        assert result.url == (
            f"v2/entities/{entity_id}/onboardings/{onboarding_id}"
            f"/legal_representatives/{legal_representative_id}/documents/{slot_key}"
        )
        assert getattr(result.headers, "content-type").startswith("multipart/form-data")
        assert result.json.multipart is True

    def test_v2_onboarding_objetization(self):
        """Test that a full onboarding payload is objetized with nested resources."""
        from fintoc.resources.v2.onboarding import Onboarding
        from fintoc.resources.v2.onboarding_document import OnboardingDocument
        from fintoc.resources.v2.onboarding_legal_representative import (
            OnboardingLegalRepresentative,
        )
        from fintoc.resources.v2.onboarding_shareholder import OnboardingShareholder
        from fintoc.utils import objetize

        payload = {
            "id": "onbprc_12345",
            "object": "onboarding",
            "entity_id": "ent_12345",
            "type": "account_holder",
            "status": "in_progress",
            "source": "api",
            "submitted_at": None,
            "reviewed_at": None,
            "submittable": True,
            "data": {"company_information": {"legal_name": "Acme SpA"}},
            "legal_representatives": [
                {
                    "id": "onblr_12345",
                    "object": "onboarding_legal_representative",
                    "first_name": "Ada",
                    "last_name": "Lovelace",
                    "email": "rep@example.com",
                    "nationality": "mx",
                    "identification_number": "AAAA010101HDFAAA01",
                    "position": "Director General",
                    "documents": [
                        {
                            "slot_key": "identification",
                            "status": "uploaded",
                            "filename": "id.pdf",
                            "uploaded_at": "2026-01-15T14:30:00Z",
                        },
                        {"slot_key": "power_of_attorney", "status": "missing"},
                    ],
                }
            ],
            "shareholders": [
                {
                    "id": "onbsh_12345",
                    "object": "onboarding_shareholder",
                    "type": "natural_person",
                    "name": "Ada",
                    "last_name": "Lovelace",
                    "percentage": 100,
                    "holder_id": "1-9",
                    "parent_id": None,
                    "document": {
                        "slot_key": "identity",
                        "status": "uploaded",
                        "filename": "id.png",
                    },
                }
            ],
            "documents": [{"slot_key": "company_constitution", "status": "missing"}],
        }

        onboarding = objetize(Onboarding, self.fintoc._client, payload)

        assert isinstance(onboarding, Onboarding)
        assert onboarding.object == "onboarding"
        assert onboarding.type == "account_holder"
        assert onboarding.status == "in_progress"
        assert onboarding.submittable is True
        assert isinstance(
            onboarding.legal_representatives[0], OnboardingLegalRepresentative
        )
        assert onboarding.legal_representatives[0].first_name == "Ada"
        assert isinstance(
            onboarding.legal_representatives[0].documents[0], OnboardingDocument
        )
        assert (
            onboarding.legal_representatives[0].documents[0].slot_key
            == "identification"
        )
        assert onboarding.legal_representatives[0].documents[1].status == "missing"
        assert isinstance(onboarding.shareholders[0], OnboardingShareholder)
        assert onboarding.shareholders[0].name == "Ada"
        assert isinstance(onboarding.shareholders[0].document, OnboardingDocument)
        assert onboarding.shareholders[0].document.slot_key == "identity"
        assert isinstance(onboarding.documents[0], OnboardingDocument)
        assert onboarding.documents[0].status == "missing"

    def test_charge_update(self):
        """Test updating a charge."""
        charge_id = "test_charge_id"

        charge = self.fintoc.charges.update(charge_id, amount=2000, currency="CLP")

        assert isinstance(charge, Charge)
        assert charge.method == "patch"
        assert charge.url == f"v1/charges/{charge_id}"
        assert charge.json.amount == 2000
        assert charge.json.currency == "CLP"

    def test_charge_cancel(self):
        """Test canceling a charge, and updating the canceled charge."""
        charge_id = "test_charge_id"

        charge = self.fintoc.charges.cancel(charge_id)

        assert isinstance(charge, Charge)
        assert charge.method == "post"
        assert charge.url == f"v1/charges/{charge_id}/cancel"

        charge.update(amount=3000)
        assert charge.method == "patch"
        assert charge.url == f"v1/charges/{charge.id}"

    def test_institutions_list(self):
        """Test listing institutions."""
        institutions = list(
            self.fintoc.institutions.list(country="cl", product="movements")
        )

        assert len(institutions) > 0
        for institution in institutions:
            assert isinstance(institution, Institution)
            assert institution.method == "get"
            assert institution.url == "v1/institutions"
            assert institution.params.country == "cl"
            assert institution.params.product == "movements"

    def test_link_invoice_get(self):
        """Test getting a specific invoice from a link."""

        def assert_invoice(invoice):
            assert isinstance(invoice, Invoice)
            assert invoice.method == "get"
            assert invoice.url == f"v1/invoices/{invoice_id}"
            assert invoice.params.link_token == link_token

        link_token = "test_link_token"
        invoice_id = "test_invoice_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_invoice(link.invoices.get(invoice_id))

        # Test using directly the manager
        assert_invoice(self.fintoc.invoices.get(invoice_id, link_token=link_token))

    def test_link_intent_create(self):
        """Test creating a link intent."""
        data = {"country": "cl", "holder_type": "business", "product": "movements"}

        link_intent = self.fintoc.link_intents.create(**data)

        assert isinstance(link_intent, LinkIntent)
        assert link_intent.method == "post"
        assert link_intent.url == "v1/link_intents"
        assert link_intent.json.country == data["country"]
        assert link_intent.json.holder_type == data["holder_type"]
        assert link_intent.json.product == data["product"]

    def test_payouts_list(self):
        """Test listing payouts."""
        payouts = list(self.fintoc.payouts.list(status="succeeded"))

        assert len(payouts) > 0
        for payout in payouts:
            assert isinstance(payout, Payout)
            assert payout.method == "get"
            assert payout.url == "v1/payouts"
            assert payout.params.status == "succeeded"

    def test_payout_get(self):
        """Test getting a specific payout."""
        payout_id = "test_payout_id"

        payout = self.fintoc.payouts.get(payout_id)

        assert isinstance(payout, Payout)
        assert payout.method == "get"
        assert payout.url == f"v1/payouts/{payout_id}"

    def test_organization_create(self):
        """Test creating a referred organization."""
        organization_data = {
            "name": "Empresa SpA",
            "tax_id": "111111111",
            "founder_email": "founder@example.com",
            "products": {
                "business_accounts": {
                    "company_basics": {"incorporation_type": "one_day_company"},
                    "shareholders": [
                        {"type": "natural_person", "name": "Test", "percentage": 60}
                    ],
                }
            },
            "external_reference": "SOL-123",
            "metadata": {"request_id": "abc"},
        }

        organization = self.fintoc.organizations.create(**organization_data)

        assert isinstance(organization, Organization)
        assert organization.method == "post"
        assert organization.url == "v1/organizations"
        assert organization.json.name == organization_data["name"]
        assert organization.json.tax_id == organization_data["tax_id"]
        assert organization.json.founder_email == organization_data["founder_email"]
        business_accounts = organization.json.products.business_accounts
        assert business_accounts.company_basics.incorporation_type == (
            "one_day_company"
        )
        assert business_accounts.shareholders[0].percentage == 60

    def test_organization_update(self):
        """Test correcting the founder email of a referred organization."""
        organization_id = "org_test_organization_id"
        update_data = {
            "previous_founder_email": "founder@exmaple.com",
            "founder_email": "founder@example.com",
        }

        organization = self.fintoc.organizations.update(organization_id, **update_data)

        assert isinstance(organization, Organization)
        assert organization.method == "patch"
        assert organization.url == f"v1/organizations/{organization_id}"
        assert organization.json.previous_founder_email == (
            update_data["previous_founder_email"]
        )
        assert organization.json.founder_email == update_data["founder_email"]

    def test_organization_instance_update(self):
        """Test updating an organization returned by create."""
        organization = self.fintoc.organizations.create(
            name="Empresa SpA",
            tax_id="111111111",
            founder_email="founder@exmaple.com",
            products={"business_accounts": {}},
        )
        organization.id = "org_test_organization_id"

        organization.update(
            previous_founder_email="founder@exmaple.com",
            founder_email="founder@example.com",
        )

        assert isinstance(organization, Organization)
        assert organization.method == "patch"
        assert organization.url == "v1/organizations/org_test_organization_id"
        assert organization.json.founder_email == "founder@example.com"

    def test_organizations_only_support_create_and_update(self):
        """Test that organizations only expose the create and update operations."""
        with pytest.raises(AttributeError):
            self.fintoc.organizations.list()
        with pytest.raises(AttributeError):
            self.fintoc.organizations.get("org_test_organization_id")

    @pytest.mark.parametrize(
        "resource_type,klass",
        [
            ("payment_intent", PaymentIntent),
            ("charge", Charge),
            ("refund", Refund),
            ("refund_adjustment", Refund),
        ],
    )
    def test_payout_resources_list(self, resource_type, klass):
        """Test listing the resources of a payout, by resource type."""
        payout_id = "test_payout_id"

        resources = list(
            self.fintoc.payouts.resources.list(
                payout_id=payout_id, resource_type=resource_type
            )
        )

        assert len(resources) > 0
        for resource in resources:
            assert isinstance(resource, klass)
            assert resource.method == "get"
            assert resource.url == f"v1/payouts/{payout_id}/resources"
            assert resource.params.resource_type == resource_type

    def test_payout_items_list(self):
        """Test listing the items of a payout."""
        payout_id = "test_payout_id"

        items = list(
            self.fintoc.payouts.items.list(
                payout_id=payout_id, resource_id="pi_12345", per_page=300
            )
        )

        assert len(items) > 0
        for item in items:
            assert isinstance(item, PayoutItem)
            assert item.method == "get"
            assert item.url == f"v1/payouts/{payout_id}/items"
            assert item.params.resource_id == "pi_12345"
            assert item.params.per_page == "300"

    def test_refund_voucher_url(self):
        """Test getting the voucher URL of a refund."""
        refund_id = "test_refund_id"

        voucher_url = self.fintoc.refunds.voucher_url(refund_id)

        assert isinstance(voucher_url, VoucherUrl)
        assert voucher_url.method == "get"
        assert voucher_url.url == f"v1/refunds/{refund_id}/voucher_url"

    def test_link_tax_statements_list(self):
        """Test listing tax statements from a link."""

        def assert_tax_statements(tax_statements):
            assert len(tax_statements) > 0
            for tax_statement in tax_statements:
                assert isinstance(tax_statement, TaxStatement)
                assert tax_statement.method == "get"
                assert tax_statement.url == "v1/tax_statements"
                assert tax_statement.params.link_token == link_token

        link_token = "test_link_token"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_tax_statements(list(link.tax_statements.list()))

        # Test using directly the manager
        assert_tax_statements(
            list(self.fintoc.tax_statements.list(link_token=link_token))
        )

    def test_link_tax_statement_get(self):
        """Test getting a specific tax statement from a link."""

        def assert_tax_statement(tax_statement):
            assert isinstance(tax_statement, TaxStatement)
            assert tax_statement.method == "get"
            assert tax_statement.url == f"v1/tax_statements/{tax_statement_id}"
            assert tax_statement.params.link_token == link_token

        link_token = "test_link_token"
        tax_statement_id = "test_tax_statement_id"

        # Test using the resource
        link = self.fintoc.links.get(link_token)
        assert_tax_statement(link.tax_statements.get(tax_statement_id))

        # Test using directly the manager
        assert_tax_statement(
            self.fintoc.tax_statements.get(tax_statement_id, link_token=link_token)
        )

    def test_v2_entity_settlement_account(self):
        """Test getting the settlement account of an entity using v2 API."""
        entity_id = "ent_12345"

        account = self.fintoc.v2.entities.settlement_account(entity_id)

        assert isinstance(account, SettlementAccount)
        assert account.method == "get"
        assert account.url == f"v2/entities/{entity_id}/settlement_account"

    def test_v2_entity_onboarding_append_document(self, tmp_path):
        """Test adding a document to a multi-file onboarding slot using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        slot_key = "incorporation_amendments"
        file_path = tmp_path / "amendment.pdf"
        file_path.write_bytes(b"%PDF-1.4 test file")

        result = self.fintoc.v2.entities.onboardings.append_document(
            onboarding_id, slot_key, str(file_path), entity_id=entity_id
        )

        assert isinstance(result, Onboarding)
        assert result.method == "post"
        assert result.url == (
            f"v2/entities/{entity_id}/onboardings/{onboarding_id}"
            f"/documents/{slot_key}"
        )
        assert getattr(result.headers, "content-type").startswith("multipart/form-data")
        assert result.json.multipart is True

    def test_v2_events_list(self):
        """Test listing events using v2 API."""
        events = list(self.fintoc.v2.events.list(type="payment_intent.succeeded"))

        assert len(events) > 0
        for event in events:
            assert isinstance(event, Event)
            assert event.method == "get"
            assert event.url == "v2/events"
            assert event.params.type == "payment_intent.succeeded"

    def test_v2_event_get(self):
        """Test getting a specific event using v2 API."""
        event_id = "evt_12345"

        event = self.fintoc.v2.events.get(event_id)

        assert isinstance(event, Event)
        assert event.method == "get"
        assert event.url == f"v2/events/{event_id}"

    def test_v2_invoice_create(self):
        """Test creating an invoice using v2 API."""
        data = {
            "customer": "cus_12345",
            "collection_method": "send_invoice",
            "lines": [
                {"amount": 60000, "currency": "CLP", "name": "Design", "quantity": 1}
            ],
        }

        invoice = self.fintoc.v2.invoices.create(**data)

        assert invoice.method == "post"
        assert invoice.url == "v2/invoices"
        assert invoice.json.customer == data["customer"]
        assert invoice.json.collection_method == data["collection_method"]
        assert invoice.json.lines[0].name == "Design"

    def test_v2_invoice_update(self):
        """Test updating an invoice using v2 API."""
        invoice_id = "test_invoice_id"

        invoice = self.fintoc.v2.invoices.update(invoice_id, metadata={"key": "value"})

        assert invoice.method == "patch"
        assert invoice.url == f"v2/invoices/{invoice_id}"
        assert invoice.json.metadata.key == "value"

    @pytest.mark.parametrize("action", ["finalize", "mark_uncollectible", "void"])
    def test_v2_invoice_actions(self, action):
        """Test invoice actions, and updating the resulting invoice."""
        invoice_id = "test_invoice_id"

        invoice = getattr(self.fintoc.v2.invoices, action)(invoice_id)

        assert invoice.method == "post"
        assert invoice.url == f"v2/invoices/{invoice_id}/{action}"

        invoice.update(metadata={"key": "value"})
        assert invoice.method == "patch"
        assert invoice.url == f"v2/invoices/{invoice.id}"

    def test_v2_invoice_pay(self):
        """Test paying an invoice using v2 API."""
        invoice_id = "test_invoice_id"

        invoice = self.fintoc.v2.invoices.pay(invoice_id, payment_method="pm_12345")

        assert invoice.method == "post"
        assert invoice.url == f"v2/invoices/{invoice_id}/pay"
        assert invoice.json.payment_method == "pm_12345"

    def test_v2_payment_intent_check_eligibility(self):
        """Test checking payment eligibility using v2 API."""
        data = {
            "amount": 100000,
            "currency": "CLP",
            "sender_account": {"institution_id": "cl_banco_de_chile"},
        }

        result = self.fintoc.v2.payment_intents.check_eligibility(**data)

        assert isinstance(result, PaymentEligibility)
        assert result.method == "post"
        assert result.url == "v2/payment_intents/check_eligibility"
        assert result.json.amount == data["amount"]
        assert result.json.sender_account.institution_id == "cl_banco_de_chile"
        assert getattr(result.headers, "idempotency-key")

    def test_v2_payment_intent_cancel(self):
        """Test canceling a payment intent using v2 API."""
        payment_intent_id = "pi_12345"

        payment_intent = self.fintoc.v2.payment_intents.cancel(payment_intent_id)

        assert payment_intent.method == "post"
        assert payment_intent.url == f"v2/payment_intents/{payment_intent_id}/cancel"

    def test_v2_payment_intent_voucher_url(self):
        """Test getting the voucher URL of a payment intent using v2 API."""
        payment_intent_id = "pi_12345"

        voucher_url = self.fintoc.v2.payment_intents.voucher_url(payment_intent_id)

        assert isinstance(voucher_url, VoucherUrl)
        assert voucher_url.method == "get"
        assert voucher_url.url == f"v2/payment_intents/{payment_intent_id}/voucher_url"

    def test_v2_payment_method_create(self, tmp_path):
        """Test creating a payment method using v2 API."""
        documents = {}
        for name in ["contract", "selfie", "id_front", "id_back"]:
            file_path = tmp_path / f"{name}.pdf"
            file_path.write_bytes(b"%PDF-1.4 test file")
            documents[name] = str(file_path)

        payment_method = self.fintoc.v2.payment_methods.create(
            type="mx_direct_debit",
            customer="cus_12345",
            mx_direct_debit={
                "account_number": "000000000000000000",
                "account_type": "clabe",
                "interval": "month",
                "max_amount": 100000,
                "consent_documents": documents,
            },
        )

        assert isinstance(payment_method, PaymentMethod)
        assert payment_method.method == "post"
        assert payment_method.url == "v2/payment_methods"
        assert getattr(payment_method.headers, "content-type").startswith(
            "multipart/form-data"
        )
        assert getattr(payment_method.headers, "idempotency-key")
        assert payment_method.json.multipart is True

    def test_v2_payment_method_cancel(self):
        """Test canceling a payment method using v2 API."""
        payment_method_id = "pm_12345"

        payment_method = self.fintoc.v2.payment_methods.cancel(payment_method_id)

        assert isinstance(payment_method, PaymentMethod)
        assert payment_method.method == "post"
        assert payment_method.url == f"v2/payment_methods/{payment_method_id}/cancel"

    def test_v2_payment_method_mandate_document(self):
        """Test getting the mandate document of a payment method using v2 API."""
        payment_method_id = "pm_12345"

        document = self.fintoc.v2.payment_methods.mandate_document(payment_method_id)

        assert isinstance(document, MandateDocument)
        assert document.method == "get"
        assert document.url == (
            f"v2/payment_methods/{payment_method_id}/mandate_document"
        )

    def test_v2_product_update(self):
        """Test updating a product using v2 API."""
        product_id = "prod_12345"

        product = self.fintoc.v2.products.update(product_id, name="New name")

        assert isinstance(product, Product)
        assert product.method == "patch"
        assert product.url == f"v2/products/{product_id}"
        assert product.json.name == "New name"

    def test_v2_setup_intent_get(self):
        """Test getting a setup intent using v2 API."""
        setup_intent_id = "seti_12345"

        setup_intent = self.fintoc.v2.setup_intents.get(setup_intent_id)

        assert isinstance(setup_intent, SetupIntent)
        assert setup_intent.method == "get"
        assert setup_intent.url == f"v2/setup_intents/{setup_intent_id}"

    def test_v2_transfer_receipt(self):
        """Test getting the receipt of a transfer using v2 API."""
        transfer_id = "tr_12345"

        receipt = self.fintoc.v2.transfers.receipt(transfer_id)

        assert isinstance(receipt, TransferReceipt)
        assert receipt.method == "get"
        assert receipt.url == f"v2/transfers/{transfer_id}/receipt"

    def test_v2_account_certificate(self):
        """Test getting the certificate of an account using v2 API."""
        account_id = "acc_12345"

        certificate = self.fintoc.v2.accounts.certificate(account_id)

        assert isinstance(certificate, AccountCertificate)
        assert certificate.method == "get"
        assert certificate.url == f"v2/accounts/{account_id}/certificate"

    def test_v2_account_number_certificate(self):
        """Test getting the certificate of an account number using v2 API."""
        account_number_id = "acno_12345"

        certificate = self.fintoc.v2.account_numbers.certificate(account_number_id)

        assert isinstance(certificate, AccountCertificate)
        assert certificate.method == "get"
        assert certificate.url == f"v2/account_numbers/{account_number_id}/certificate"

    def test_v2_crossborder_quote_create(self):
        """Test creating a crossborder quote using v2 API."""
        quote = self.fintoc.v2.crossborder.quotes.create(
            direction="mx_to_usd", source_amount=200001
        )

        assert isinstance(quote, CrossborderQuote)
        assert quote.method == "post"
        assert quote.url == "v2/crossborder/quotes"
        assert quote.json.direction == "mx_to_usd"
        assert quote.json.source_amount == 200001

    def test_v2_crossborder_quote_get(self):
        """Test getting a crossborder quote using v2 API."""
        quote_id = "xbq_12345"

        quote = self.fintoc.v2.crossborder.quotes.get(quote_id)

        assert isinstance(quote, CrossborderQuote)
        assert quote.method == "get"
        assert quote.url == f"v2/crossborder/quotes/{quote_id}"

    def test_v2_crossborder_beneficiaries_list(self):
        """Test listing crossborder beneficiaries using v2 API."""
        beneficiaries = list(self.fintoc.v2.crossborder.beneficiaries.list())

        assert len(beneficiaries) > 0
        for beneficiary in beneficiaries:
            assert isinstance(beneficiary, CrossborderBeneficiary)
            assert beneficiary.method == "get"
            assert beneficiary.url == "v2/crossborder/beneficiaries"

    def test_v2_crossborder_beneficiary_get(self):
        """Test getting a crossborder beneficiary using v2 API."""
        beneficiary_id = "xbb_12345"

        beneficiary = self.fintoc.v2.crossborder.beneficiaries.get(beneficiary_id)

        assert isinstance(beneficiary, CrossborderBeneficiary)
        assert beneficiary.method == "get"
        assert beneficiary.url == f"v2/crossborder/beneficiaries/{beneficiary_id}"

    def test_v2_crossborder_beneficiary_create(self):
        """Test creating a crossborder beneficiary using v2 API."""
        beneficiary = self.fintoc.v2.crossborder.beneficiaries.create(
            holder_type="business",
            business_name="Acme LLC",
            account_identifier="123456789",
            routing_number="021000021",
            bank_name="JPMorgan Chase Bank, N.A.",
            address={"street_line1": "100 Main St", "country": "US"},
        )

        assert isinstance(beneficiary, CrossborderBeneficiary)
        assert beneficiary.method == "post"
        assert beneficiary.url == "v2/crossborder/beneficiaries"
        assert beneficiary.json.holder_type == "business"
        assert beneficiary.json.address.country == "US"

    def test_v2_crossborder_beneficiary_delete(self):
        """Test archiving a crossborder beneficiary using v2 API."""
        beneficiary_id = "xbb_12345"

        result = self.fintoc.v2.crossborder.beneficiaries.delete(beneficiary_id)

        assert result == beneficiary_id

    def test_v2_crossborder_transfers_list(self):
        """Test listing crossborder transfers using v2 API."""
        transfers = list(
            self.fintoc.v2.crossborder.transfers.list(direction="mx_to_usd")
        )

        assert len(transfers) > 0
        for transfer in transfers:
            assert isinstance(transfer, CrossborderTransfer)
            assert transfer.method == "get"
            assert transfer.url == "v2/crossborder/transfers"
            assert transfer.params.direction == "mx_to_usd"

    def test_v2_crossborder_transfer_get(self):
        """Test getting a crossborder transfer using v2 API."""
        transfer_id = "xbt_12345"

        transfer = self.fintoc.v2.crossborder.transfers.get(transfer_id)

        assert isinstance(transfer, CrossborderTransfer)
        assert transfer.method == "get"
        assert transfer.url == f"v2/crossborder/transfers/{transfer_id}"

    def test_v2_crossborder_transfer_create(self):
        """Test creating a crossborder transfer using v2 API."""
        transfer = self.fintoc.v2.crossborder.transfers.create(
            quote_id="xbq_12345", beneficiary_id="xbb_12345", reference="Factura 123"
        )

        assert isinstance(transfer, CrossborderTransfer)
        assert transfer.method == "post"
        assert transfer.url == "v2/crossborder/transfers"
        assert transfer.json.quote_id == "xbq_12345"
        assert transfer.json.beneficiary_id == "xbb_12345"

    def test_v2_crossborder_transfer_cancel(self):
        """Test canceling a crossborder transfer using v2 API."""
        transfer_id = "xbt_12345"

        transfer = self.fintoc.v2.crossborder.transfers.cancel(transfer_id)

        assert isinstance(transfer, CrossborderTransfer)
        assert transfer.method == "post"
        assert transfer.url == f"v2/crossborder/transfers/{transfer_id}/cancel"

    def test_v2_crossborder_transfer_simulate_credit(self):
        """Test simulating the credit of a crossborder transfer using v2 API."""
        transfer_id = "xbt_12345"

        transfer = self.fintoc.v2.crossborder.transfers.simulate_credit(transfer_id)

        assert isinstance(transfer, CrossborderTransfer)
        assert transfer.method == "post"
        assert transfer.url == (
            f"v2/crossborder/transfers/{transfer_id}/simulate_credit"
        )

    def test_v2_crossborder_transfer_simulate_deposit(self):
        """Test simulating the deposit of a crossborder transfer using v2 API."""
        transfer_id = "xbt_12345"

        transfer = self.fintoc.v2.crossborder.transfers.simulate_deposit(transfer_id)

        assert isinstance(transfer, CrossborderTransfer)
        assert transfer.method == "post"
        assert transfer.url == (
            f"v2/crossborder/transfers/{transfer_id}/simulate_deposit"
        )

    def test_v2_crossborder_invoice_create(self, tmp_path):
        """Test uploading a crossborder invoice using v2 API."""
        file_path = tmp_path / "invoice-001.pdf"
        file_path.write_bytes(b"%PDF-1.4 test file")

        invoice = self.fintoc.v2.crossborder.invoices.create(str(file_path))

        assert isinstance(invoice, CrossborderInvoice)
        assert invoice.method == "post"
        assert invoice.url == "v2/crossborder/invoices"
        assert getattr(invoice.headers, "content-type").startswith(
            "multipart/form-data"
        )
        assert invoice.json.multipart is True

    def test_v2_crossborder_invoice_create_with_file_object(self):
        """Test uploading a crossborder invoice from a file object using v2 API."""
        file = io.BytesIO(b"%PDF-1.4 test file")

        invoice = self.fintoc.v2.crossborder.invoices.create(file)

        assert isinstance(invoice, CrossborderInvoice)
        assert invoice.method == "post"
        assert invoice.url == "v2/crossborder/invoices"
        assert invoice.json.multipart is True


class TestFintocCustomResponses:
    """Tests for operations whose responses the shared HTTP mock can't represent."""

    @pytest.fixture(autouse=True)
    def mock_transport(self, monkeypatch):
        """Record the requests sent and answer them with :self.response:."""
        self.requests = []
        self.response = {}

        def handler(request):
            request.read()
            self.requests.append(request)
            return httpx.Response(200, json=self.response)

        monkeypatch.setattr(
            Client, "_client", httpx.Client(transport=httpx.MockTransport(handler))
        )

    def setup_method(self):
        """Set up the test environment."""
        self.fintoc = Fintoc("test_api_key")

    def test_links_exchange(self):
        """Test exchanging a link, and using its link token afterwards."""
        self.response = {"id": "link_12345", "link_token": "link_12345_token_abc"}

        link = self.fintoc.links.exchange("exchange_token_123")

        request = self.requests[-1]
        assert request.method == "GET"
        assert request.url.path == "/v1/links/exchange"
        assert request.url.params["exchange_token"] == "exchange_token_123"
        assert isinstance(link, Link)
        assert link.link_token == "link_12345_token_abc"

        self.response = []
        list(link.accounts.list())
        request = self.requests[-1]
        assert request.url.path == "/v1/accounts"
        assert request.url.params["link_token"] == "link_12345_token_abc"

        self.response = {"id": "link_12345"}
        link.update(active=False)
        request = self.requests[-1]
        assert request.method == "PATCH"
        assert request.url.path == "/v1/links/link_12345_token_abc"

    @pytest.mark.parametrize(
        "resource_type,expected",
        [
            ("refund", ["refund"]),
            (["refund", "chargeback"], ["refund", "chargeback"]),
            (None, []),
        ],
    )
    def test_payout_items_list_resource_type(self, resource_type, expected):
        """Test filtering the items of a payout by one or more resource types."""
        self.response = [{"id": "poi_12345", "object": "payout_item"}]

        items = list(
            self.fintoc.payouts.items.list(
                payout_id="po_12345", resource_type=resource_type
            )
        )

        request = self.requests[-1]
        assert request.method == "GET"
        assert request.url.path == "/v1/payouts/po_12345/items"
        assert request.url.params.get_list("resource_type[]") == expected
        assert "resource_type" not in request.url.params
        assert len(items) == 1
        assert isinstance(items[0], PayoutItem)
        assert items[0].id == "poi_12345"

    def test_v2_payment_method_create_multipart_fields(self):
        """Test the multipart encoding of a payment method creation."""
        self.response = {"id": "pm_12345", "object": "payment_method"}

        payment_method = self.fintoc.v2.payment_methods.create(
            type="mx_direct_debit",
            customer="cus_12345",
            mx_direct_debit={
                "account_number": "000000000000000000",
                "account_type": "clabe",
                "interval": "month",
                "interval_count": 1,
                "max_amount": 100000,
                "institution_id": None,
                "account_holder": {"rfc": "AAA010101AAA"},
                "consent_documents": {
                    "contract": io.BytesIO(b"contract"),
                    "selfie": io.BytesIO(b"selfie"),
                    "id_front": io.BytesIO(b"id_front"),
                    "id_back": io.BytesIO(b"id_back"),
                },
            },
            idempotency_key="idem_12345",
        )

        request = self.requests[-1]
        body = request.content.decode("latin-1")
        assert request.method == "POST"
        assert request.url.path == "/v2/payment_methods"
        assert request.headers["idempotency-key"] == "idem_12345"
        assert request.headers["content-type"].startswith("multipart/form-data")
        fields = {
            "type": "mx_direct_debit",
            "customer": "cus_12345",
            "mx_direct_debit[account_number]": "000000000000000000",
            "mx_direct_debit[account_type]": "clabe",
            "mx_direct_debit[interval]": "month",
            "mx_direct_debit[interval_count]": "1",
            "mx_direct_debit[max_amount]": "100000",
            "mx_direct_debit[account_holder][rfc]": "AAA010101AAA",
        }
        for name, value in fields.items():
            assert f'name="{name}"\r\n\r\n{value}\r\n' in body
        assert "institution_id" not in body
        for name in ["contract", "selfie", "id_front", "id_back"]:
            assert (
                f'name="mx_direct_debit[consent_documents][{name}]"; '
                f'filename="{name}"'
            ) in body
            assert f"\r\n\r\n{name}\r\n" in body
        assert isinstance(payment_method, PaymentMethod)
        assert payment_method.id == "pm_12345"

    def test_v2_payment_method_installments(self):
        """Test getting the installments of a payment method using v2 API."""
        self.response = {"available_installments": [3, 6, 12]}

        installments = self.fintoc.v2.payment_methods.installments(
            "pm_12345", amount=100000, currency="CLP"
        )

        request = self.requests[-1]
        assert request.method == "GET"
        assert request.url.path == "/v2/payment_methods/pm_12345/installments"
        assert request.url.params["amount"] == "100000"
        assert request.url.params["currency"] == "CLP"
        assert isinstance(installments, PaymentMethodInstallments)
        assert installments.available_installments == [3, 6, 12]

    @pytest.mark.parametrize(
        "method,args",
        [
            ("upload_document", ("company_constitution",)),
            ("append_document", ("incorporation_amendments",)),
            ("upload_shareholder_document", ("onbsh_12345",)),
            ("upload_legal_representative_document", ("onblr_12345", "identification")),
        ],
    )
    def test_v2_entity_onboarding_upload_nameless_file_like(self, method, args):
        """Test that nameless file-like uploads are sent with a filename."""
        self.response = {"id": "onbprc_12345", "object": "onboarding"}

        getattr(self.fintoc.v2.entities.onboardings, method)(
            "onbprc_12345", *args, io.BytesIO(b"%PDF-1.4"), entity_id="ent_12345"
        )

        body = self.requests[-1].content.decode("latin-1")
        assert 'name="file"; filename="file"' in body

    def test_v2_entity_onboarding_delete_document(self):
        """Test deleting a document from an onboarding slot using v2 API."""
        entity_id = "ent_12345"
        onboarding_id = "onbprc_12345"
        slot_key = "incorporation_amendments"
        document_id = "onbdoc_12345"
        self.response = {"id": onboarding_id, "object": "onboarding", "documents": []}

        onboarding = self.fintoc.v2.entities.onboardings.delete_document(
            onboarding_id, slot_key, document_id, entity_id=entity_id
        )

        request = self.requests[-1]
        assert request.method == "DELETE"
        assert request.url.path == (
            f"/v2/entities/{entity_id}/onboardings/{onboarding_id}"
            f"/documents/{slot_key}/{document_id}"
        )
        assert isinstance(onboarding, Onboarding)
        assert onboarding.id == onboarding_id

    def test_v2_subscription_detach_payment_method(self):
        """Test detaching the payment method of a subscription, and updating it."""
        subscription_id = "sub_12345"
        self.response = {"id": subscription_id, "object": "subscription"}

        subscription = self.fintoc.v2.subscriptions.detach_payment_method(
            subscription_id
        )

        request = self.requests[-1]
        assert request.method == "DELETE"
        assert request.url.path == f"/v2/subscriptions/{subscription_id}/payment_method"
        assert subscription.id == subscription_id

        subscription.update(metadata={"key": "value"})
        request = self.requests[-1]
        assert request.method == "PATCH"
        assert request.url.path == f"/v2/subscriptions/{subscription_id}"

    def test_v2_crossborder_transfer_get_beneficiary(self):
        """Test that a crossborder transfer objetizes its beneficiary."""
        transfer_id = "xbt_12345"
        self.response = {
            "id": transfer_id,
            "object": "crossborder_transfer",
            "fees": [{"name": "fixed_fee", "amount": 27069, "currency": "MXN"}],
            "beneficiary": {
                "id": "xbb_12345",
                "object": "crossborder_beneficiary",
                "address": {"country": "US"},
            },
        }

        transfer = self.fintoc.v2.crossborder.transfers.get(transfer_id)

        request = self.requests[-1]
        assert request.method == "GET"
        assert request.url.path == f"/v2/crossborder/transfers/{transfer_id}"
        assert isinstance(transfer, CrossborderTransfer)
        assert isinstance(transfer.beneficiary, CrossborderBeneficiary)
        assert transfer.beneficiary.address.country == "US"
        assert transfer.fees[0].amount == 27069

    def test_v2_account_certificate_fields(self):
        """Test that an account certificate exposes its download URL."""
        account_id = "acc_12345"
        self.response = {
            "object": "account_certificate",
            "account_id": account_id,
            "account_number_id": "acno_12345",
            "download_url": "https://storage.example.com/certificate.pdf",
            "expires_at": "2026-11-09T18:05:00Z",
        }

        certificate = self.fintoc.v2.accounts.certificate(account_id)

        request = self.requests[-1]
        assert request.method == "GET"
        assert request.url.path == f"/v2/accounts/{account_id}/certificate"
        assert isinstance(certificate, AccountCertificate)
        assert certificate.download_url == "https://storage.example.com/certificate.pdf"


if __name__ == "__main__":
    pytest.main()
