<h1 align="center">Fintoc meets Python 🐍</h1>

<p align="center">
    <em>
        You have just found the Python-flavored client of <a href="https://fintoc.com/" target="_blank">Fintoc</a>.
    </em>
</p>

<p align="center">
<a href="https://pypi.org/project/fintoc" target="_blank">
    <img src="https://img.shields.io/pypi/v/fintoc?label=version&logo=python&logoColor=%23fff&color=306998" alt="PyPI - Version">
</a>

<a href="https://github.com/fintoc-com/fintoc-python/actions?query=workflow%3Atests" target="_blank">
    <img src="https://img.shields.io/github/workflow/status/fintoc-com/fintoc-python/tests?label=tests&logo=python&logoColor=%23fff" alt="Tests">
</a>

<a href="https://codecov.io/gh/fintoc-com/fintoc-python" target="_blank">
    <img src="https://img.shields.io/codecov/c/gh/fintoc-com/fintoc-python?label=coverage&logo=codecov&logoColor=ffffff" alt="Coverage">
</a>

<a href="https://github.com/fintoc-com/fintoc-python/actions?query=workflow%3Alinters" target="_blank">
    <img src="https://img.shields.io/github/workflow/status/fintoc-com/fintoc-python/linters?label=linters&logo=github" alt="Linters">
</a>
</p>

## Table of Contents
- [Installation](#installation)
- [Usage](#usage)
  - [Quickstart](#quickstart)
  - [Calling endpoints](#calling-endpoints)
    - [list](#list)
    - [get](#get)
    - [create](#create)
    - [update](#update)
    - [delete](#delete)
    - [V2 Endpoints](#v2-endpoints)
    - [Nested actions or resources](#nested-actions-or-resources)
    - [Entity onboardings](#entity-onboardings)
    - [Links](#links)
    - [Payouts](#payouts)
    - [Organizations](#organizations)
    - [Payment methods](#payment-methods)
    - [Account certificates](#account-certificates)
    - [Crossborder](#crossborder)
    - [Transfer batches](#transfer-batches)
  - [Webhook Signature Validation](#webhook-signature-validation)
  - [Idempotency Keys](#idempotency-keys)
  - [Generate the JWS Signature](#gnerate-the-jws-signature)
  - [Serialization](#serialization)
- [Acknowledgements](#acknowledgements)

## Installation

Install using pip!

```sh
pip install fintoc
```

**Note:** This SDK requires [**Python 3.6+**](https://docs.python.org/3/whatsnew/3.6.html).

## Usage

The idea behind this SDK is to stick to the API design as much as possible, so that it feels ridiculously natural to use even while only reading the raw API documentation.

### Quickstart

To be able to use this SDK, you first need to get your secret API Key from the [Fintoc Dashboard](https://dashboard.fintoc.com/login). Once you have your API key, all you need to do is initialize a `Fintoc` object with it and you're ready to start enjoying Fintoc!

```python
from fintoc import Fintoc

client = Fintoc("your_api_key")

# list all succeeded payment intents since the beginning of 2025
payment_intents = client.payment_intents.list(since="2025-01-01", status="succeeded")
for pi in payment_intents:
    print(pi.created_at, pi.amount, pi.customer_email)

# Get a specific payment intent
payment_intent = client.payment_intents.get("pi_12345235412")
print(payment_intent.customer_email)
```

### Calling endpoints

The SDK provides direct access to Fintoc API resources following the API structure. Simply use the resource name and follow it by the appropriate action you want.

Notice that **not every resource has all of the methods**, as they correspond to the API capabilities.

#### `list`

You can use the `list` method to list all the instances of the resource:

```python
webhook_endpoints = client.webhook_endpoints.list()
```

The `list` method returns **a generator** with all the instances of the resource. This method can also receive the arguments that the API receives for that specific resource. For example, the `PaymentIntent` resource can be filtered using `since` and `until`, so if you wanted to get a range of `payment intents`, all you need to do is to pass the parameters to the method:

```python
payment_intents = client.payment_intents.list(since="2025-01-01", until="2025-02-01")
```

You can also pass the `lazy=False` parameter to the method to force the SDK to return a list of all the instances of the resource instead of the generator. **Beware**: this could take **very long**, depending on the amount of instances that exist of said resource:

```python
payment_intents = client.payment_intents.list(since="2025-01-01", until="2025-02-01", lazy=False)

isinstance(payment_intents, list)  # True
```

#### `get`

You can use the `get` method to get a specific instance of the resource:

```python
payment_intent = client.payment_intents.get("pi_8anqVLlBC8ROodem")
```

#### `create`

You can use the `create` method to create an instance of the resource:

```python
webhook_endpoint = client.webhook_endpoints.create(
    url="https://webhook.site/58gfb429-c33c-20c7-584b-d5ew3y3202a0",
    enabled_events=["link.credentials_changed"],
    description="Fantasting webhook endpoint",
)
```

The `create` method of the managers creates and returns a new instance of the resource. The attributes used for creating the object are passed as `kwargs`, and correspond to the parameters specified by the API documentation for the creation of said resource.

#### `update`

You can use the `update` method to update an instance of the resource:

```python
webhook_endpoint = client.webhook_endpoints.update(
    "we_8anqVLlBC8ROodem",
    enabled_events=["account.refresh_intent.succeeded"],
    disabled=True,
)
```

The `update` method updates and returns an existing instance of the resource using its identifier to find it. The first parameter of the method corresponds to the identifier being used to find the existing instance of the resource. The attributes to be modified are passed as `kwargs`, and correspond to the parameters specified by the API documentation for the update action of said resource.

#### `delete`

You can use the `delete` method to delete an instance of the resource:

```python
deleted_identifier = client.webhook_endpoints.delete("we_8anqVLlBC8ROodem")
```

The `delete` method deletes an existing instance of the resource using its identifier to find it and returns the identifier.

#### v2 Endpoints

To call v2 API endpoints, like the [Transfers API](https://docs.fintoc.com/reference/transfers), you need to prepend the resource name with the `v2` namespace, the same as the API does it:

```python
transfer = client.v2.transfers.create(
    amount=49523,
    currency="mxn",
    account_id="acc_123545",
    counterparty={"account_number": "014180655091438298"},
    metadata={"factura": "14814"},
)
```

#### Nested actions or resources

To call nested actions just call the method as it appears in the API. For example to [simulate receiving a transfer for the Transfers](https://docs.fintoc.com/reference/receive-an-inbound-transfer) product you can do:

```python
transfer = client.v2.simulate.receive_transfer(
    amount=9912400,
    currency="mxn",
    account_number_id="acno_2vF18OHZdXXxPJTLJ5qghpo1pdU",
)
```

#### Entity onboardings

[Entity onboardings](https://docs.fintoc.com/reference/entity-onboardings) are nested
under an entity, so every call takes the `entity_id` of the entity that owns them.

```python
onboardings = client.v2.entities.onboardings.list(entity_id="ent_8anBwgZktbZH6ydyHa6Tm0eM")
onboarding = client.v2.entities.onboardings.get(
    "onbprc_0ujsswThIGTUYm2K8FjOOfXtY1K", entity_id="ent_8anBwgZktbZH6ydyHa6Tm0eM"
)
```

To create one, pass the `type` of onboarding to run (`account_holder` or
`settlement_recipient`) and the onboarding `data`:

```python
onboarding = client.v2.entities.onboardings.create(
    entity_id="ent_8anBwgZktbZH6ydyHa6Tm0eM",
    type="account_holder",
    data={
        "company_information": {
            "incorporation_date": "2020-01-15",
            "business_activity": "Servicios financieros",
            "fiscal_address": "Av. Reforma 123, CDMX",
            "business_address": "Av. Insurgentes 456, CDMX",
            "settlement_account": "646180357600000013",
            "phone": "+521111111111",
        },
        "legal_representatives": [
            {
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "ada@example.com",
                "nationality": "mx",
                "identification_number": "AAAA010101HDFAAA01",
                "position": "Director General",
            }
        ],
        "transactional_profile": {
            "resource_origins": ["trusts", "investments"],
            "monthly_amount_range": "1_500000",
            "monthly_operations_range": "1_15000",
        },
        "shareholders": [
            {
                "type": "natural_person",
                "name": "Ada",
                "last_name": "Lovelace",
                "nationality": "mx",
                "percentage": 100,
                "holder_id": "AAAA010101AAA",
            }
        ],
    },
)
```

Documents are uploaded one slot at a time. The file can be a path or a binary file-like
object:

```python
entity_id = "ent_8anBwgZktbZH6ydyHa6Tm0eM"
onboarding_id = "onbprc_0ujsswThIGTUYm2K8FjOOfXtY1K"

client.v2.entities.onboardings.upload_document(
    onboarding_id, "tax_registration_certificate", "csf.pdf", entity_id=entity_id
)
client.v2.entities.onboardings.upload_shareholder_document(
    onboarding_id, "onbsh_0ujsswThIGTUYm2K8FjOOfXtY1K", "id.png", entity_id=entity_id
)
client.v2.entities.onboardings.upload_legal_representative_document(
    onboarding_id,
    "onblr_0ujsswThIGTUYm2K8FjOOfXtY1K",
    "identification",
    "id.png",
    entity_id=entity_id,
)
```

Slots that accept more than one file, such as `incorporation_amendments`, take additional
files with `append_document`. Each file is listed in the onboarding's `documents`, and its
`id` lets you delete it:

```python
onboarding = client.v2.entities.onboardings.append_document(
    onboarding_id, "incorporation_amendments", "amendment.pdf", entity_id=entity_id
)
onboarding = client.v2.entities.onboardings.delete_document(
    onboarding_id,
    "incorporation_amendments",
    onboarding.documents[0].id,
    entity_id=entity_id,
)
```

Once every required field and document is complete, `submittable` turns `True` and the
onboarding can be sent for review:

```python
onboarding = client.v2.entities.onboardings.submit(onboarding_id, entity_id=entity_id)
```

#### Links

After the account holder connects their account through the widget, exchange the
`exchange_token` for the link. The resulting link includes its `link_token`, used to fetch
the link's resources:

```python
link = client.links.exchange("exchange_token_123")
accounts = link.accounts.list()
tax_statements = link.tax_statements.list()
```

#### Payouts

The resources a payout disburses or discounts are nested under the payout. Use
`resource_type` (`payment_intent`, `charge`, `refund` or `refund_adjustment`) to choose
which ones to list:

```python
payouts = client.payouts.list(status="succeeded")
charges = client.payouts.resources.list(
    payout_id="po_0ujsswThIGTUYm2K8FjOOfXtY1K", resource_type="charge"
)
```

Once a payout's `items_status` is `ready`, list the items that make it up. Pass one
`resource_type` or a list of them to filter the items:

```python
items = client.payouts.items.list(
    payout_id="po_0ujsswThIGTUYm2K8FjOOfXtY1K",
    resource_type=["refund", "chargeback"],
)
for item in items:
    print(item.resource_id, item.net)
```

#### Organizations

Partnerships can create an organization for a company they refer. In `test` mode, the
API returns a mock organization:

```python
organization = client.organizations.create(
    name="Empresa SpA",
    tax_id="111111111",
    founder_email="founder@example.com",
    products={
        "business_accounts": {
            "company_basics": {"incorporation_type": "one_day_company"},
        },
    },
    external_reference="SOL-123",
)
```

They can also correct the founder email of an organization they referred:

```python
organization = client.organizations.update(
    "org_0ujsswThIGTUYm2K8FjOOfXtY1K",
    previous_founder_email="founder@exmaple.com",
    founder_email="founder@example.com",
)
```

#### Payment methods

Mexican direct debit mandates are created with a `multipart/form-data` request, so the
consent documents can be paths or binary file-like objects:

```python
payment_method = client.v2.payment_methods.create(
    type="mx_direct_debit",
    customer="cus_0ujsswThIGTUYm2K8FjOOfXtY1K",
    mx_direct_debit={
        "account_number": "000000000000000000",
        "account_type": "clabe",
        "interval": "month",
        "interval_count": 1,
        "max_amount": 100000,
        "consent_documents": {
            "contract": "contract.pdf",
            "selfie": "selfie.jpg",
            "id_front": "id_front.jpg",
            "id_back": "id_back.jpg",
        },
    },
)
```

The installments available to pay an amount with a saved card are returned as a list of
numbers of installments, empty when the card doesn't take installments:

```python
installments = client.v2.payment_methods.installments(
    "pm_31yYL7h9LVPg121AgFtCyJPDsgM", amount=100000, currency="CLP"
)
print(installments.available_installments)  # [3, 6, 12]
```

#### Account certificates

Mexican accounts and account numbers have a certificate (constancia de cuenta) with a
temporary `download_url` for its PDF:

```python
certificate = client.v2.accounts.certificate("acc_31yYL7h9LVPg121AgFtCyJPDsgM")
certificate = client.v2.account_numbers.certificate("acno_31yYL5uOb39vzvRIszPhoXYMjt4")
print(certificate.download_url, certificate.expires_at)
```

#### Crossborder

Crossborder quotes, beneficiaries, invoices and transfers are under the `v2.crossborder` namespace.
Create a quote to lock the exchange rate, and accept it with a transfer to a beneficiary:

```python
beneficiary = client.v2.crossborder.beneficiaries.create(
    holder_type="business",
    business_name="Acme LLC",
    account_identifier="123456789",
    routing_number="021000021",
    bank_name="JPMorgan Chase Bank, N.A.",
    address={
        "street_line1": "100 Main St",
        "city": "New York",
        "state": "NY",
        "postal_code": "10001",
        "country": "US",
    },
)
quote = client.v2.crossborder.quotes.create(direction="mx_to_usd", source_amount=200001)
transfer = client.v2.crossborder.transfers.create(
    quote_id=quote.id, beneficiary_id=beneficiary.id, reference="Factura 123"
)
print(transfer.funding_instructions.clabe)

# Transfers to China or Hong Kong use mx_to_cn_hk quotes, locked by the USD the
# cn_hk_bank beneficiary receives, and need the invoice (a PDF) that supports them
cn_hk_beneficiary = client.v2.crossborder.beneficiaries.get("xbb_cn_hk_beneficiary_id")
quote = client.v2.crossborder.quotes.create(
    direction="mx_to_cn_hk",
    target_amount=500000,
    beneficiary_id=cn_hk_beneficiary.id,
)
invoice = client.v2.crossborder.invoices.create("invoice-001.pdf")
transfer = client.v2.crossborder.transfers.create(
    quote_id=quote.id,
    beneficiary_id=cn_hk_beneficiary.id,
    reference="Factura 123",
    invoice_id=invoice.id,
)

# Transfers to the euro zone pay an iban beneficiary with a BIC, using mx_to_eur quotes
eur_beneficiary = client.v2.crossborder.beneficiaries.create(
    account_scheme="iban",
    holder_type="business",
    business_name="Acme GmbH",
    account_identifier="DE89370400440532013000",
    bic="COBADEFFXXX",
    bank_name="Commerzbank",
    country="DE",
)
quote = client.v2.crossborder.quotes.create(
    direction="mx_to_eur", target_amount=100000, beneficiary_id=eur_beneficiary.id
)
transfer = client.v2.crossborder.transfers.create(
    quote_id=quote.id, beneficiary_id=eur_beneficiary.id, reference="Factura 123"
)

# Cancel a transfer that is still waiting for its funds
transfer = client.v2.crossborder.transfers.cancel(transfer.id)

# In test mode, simulate the credit of a transfer
transfer = client.v2.crossborder.transfers.simulate_credit(transfer.id)

# In test mode, simulate the crypto deposit of a usdt_to_mx or usdc_to_mx transfer
transfer = client.v2.crossborder.transfers.simulate_deposit(transfer.id)
```

#### Transfer batches

Transfer batches let you send several transfers in a single request. Creating one
requires the [JWS Signature](#generate-the-jws-signature):

```python
transfer_batch = client.v2.transfer_batches.create(
    description="Payroll October",
    currency="mxn",
    transfers=[
        {
            "account_id": "acc_123545",
            "amount": 49523,
            "counterparty": {"account_number": "014180655091438298"},
            "comment": "Salary",
            "metadata": {"employee_id": "123"},
        },
    ],
)
```

To list them, filtering by creation date:

```python
transfer_batches = client.v2.transfer_batches.list(
    since="2026-01-01T00:00:00Z", until="2026-02-01T00:00:00Z"
)
```

### Webhook Signature Validation

To ensure the authenticity of incoming webhooks from Fintoc, you should always validate the signature. The SDK provides a `WebhookSignature` class to verify the `Fintoc-Signature` header

```python
WebhookSignature.verify_header(
    payload=request.get_data().decode('utf-8'),
    header=request.headers.get('Fintoc-Signature'),
    secret='your_webhook_secret'
)
```

The `verify_header` method takes the following parameters:
- `payload`: The raw request body as a string
- `header`: The Fintoc-Signature header value
- `secret`: Your webhook secret key (found in your Fintoc dashboard)
- `tolerance`: (Optional) Number of seconds to tolerate when checking timestamp (default: 300)

If the signature is invalid or the timestamp is outside the tolerance window, a `WebhookSignatureError` will be raised with a descriptive message.

For a complete example of handling webhooks, see [examples/webhook.py](examples/webhook.py).

### Idempotency Keys

You can provide an [Idempotency Key](https://docs.fintoc.com/reference/idempotent-requests) using the `idempotency_key` argument. For example:

```python
transfer = client.v2.transfers.create(
    idempotency_key="12345678910"
    amount=49523,
    currency="mxn",
    account_id="acc_123545",
    counterparty={"account_number": "014180655091438298"},
    metadata={"factura": "14814"},
)
```

### Generate the JWS Signature

Some endpoints need a [JWS Signature](https://docs.fintoc.com/docs/setting-up-jws-keys), in addition to your API Key, to verify the integrity and authenticity of API requests. To generate the signature, initialize the Fintoc client with the `jws_private_key` argument, and the SDK will handle the rest:

```python
import os

from fintoc import Fintoc

# Provide a path to your PEM file
client = Fintoc("your_api_key", jws_private_key="private_key.pem")

# Or pass the PEM key directly as a string
client = Fintoc("your_api_key", jws_private_key=os.environ.get('JWS_PRIVATE_KEY'))

# You can now create transfers securely
```


### Serialization

Any resource of the SDK can be serialized! To get the serialized resource, just call the `serialize` method!

```python
payment_intent = client.payment_intents.list(lazy=False)[0]

serialization = payment_intent.serialize()
```

The serialization corresponds to a dictionary with only simple types, that can be JSON-serialized.

## Acknowledgements

The first version of this SDK was originally designed and handcrafted by [**@nebil**](https://github.com/nebil),
[ad](https://en.wikipedia.org/wiki/Ad_honorem) [piscolem](https://en.wiktionary.org/wiki/piscola).
He built it with the help of Gianni Roberto's [Picchi 2](https://www.youtube.com/watch?v=WqjUlmkYr2g).
