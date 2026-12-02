# Adyen Python payment link inspection

This runnable Flow calls `getPaymentLink` through the static `adyen` connection, persists the selected payment link status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/adyen/python`, run `uv run python -m examples.payment_link_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `AdyenPaymentLinkInspectionPython` with a unique Flow ID and input `{"paymentLinkId":"PL50C5F751CED39G71"}`. Replace the sample payment link ID with one returned by Adyen.


## Adyen checkout Flows

The same Worker registers the Flows in [`operations.py`](operations.py). Start them by Flow type with a Dex Client and the matching JSON input. Use identifiers and funds from an authorized Adyen test account when exercising the examples.

| Flow type | Example input |
| --- | --- |
| `AdyenLookupCardBrandsByBINPython` | `{"countryCode":"US","issuerBin":"411111","merchantAccount":"TestMerchant"}` |
| `AdyenCapturePaymentPython` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenCancelPaymentPython` | `{"merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenRefundPaymentPython` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenReversePaymentPython` | `{"merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenUpdateAuthorisedAmountPython` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenListPaymentMethodsPython` | `{"amountMinorUnits":1200,"countryCode":"NL","currencyCode":"EUR","merchantAccount":"TestMerchant"}` |
| `AdyenCreatePaymentLinkPython` | `{"amountMinorUnits":1200,"countryCode":"NL","currencyCode":"EUR","merchantAccount":"TestMerchant","reference":"order-100"}` |
| `AdyenExpirePaymentLinkPython` | `{"paymentLinkId":"PL50C5F751CED39G71"}` |

Enter payment amounts in minor units and supply exactly six digits for the BIN lookup. Use the [connector guide](../../../README.md) to find the final webhook outcome for a modification.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the Python package directory.

```sh
dexcli visualize examples/payment_link_inspection/operations.py --flow AdyenCreatePaymentLinkPython --python .venv/bin/python \
  --schema-version 2.0 --lint app --json --out - --open=false
```
