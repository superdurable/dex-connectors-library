# Adyen TypeScript payment link inspection

This runnable Flow calls `getPaymentLink` through the static `adyen` connection and persists the selected payment link status. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/adyen/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <paymentLink-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.


## Adyen checkout Flows

The same Worker registers the Flows in [`operations.ts`](operations.ts). Start them by Flow type with a Dex Client and the matching JSON input. Use identifiers and funds from an authorized Adyen test account when exercising the examples.

| Flow type | Example input |
| --- | --- |
| `AdyenLookupCardBrandsByBINTypeScript` | `{"countryCode":"US","issuerBin":"411111","merchantAccount":"TestMerchant"}` |
| `AdyenCapturePaymentTypeScript` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenCancelPaymentTypeScript` | `{"merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenRefundPaymentTypeScript` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenReversePaymentTypeScript` | `{"merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenUpdateAuthorisedAmountTypeScript` | `{"amountMinorUnits":1200,"currencyCode":"EUR","merchantAccount":"TestMerchant","paymentPspReference":"881617891407032C","reference":"case-100"}` |
| `AdyenListPaymentMethodsTypeScript` | `{"amountMinorUnits":1200,"countryCode":"NL","currencyCode":"EUR","merchantAccount":"TestMerchant"}` |
| `AdyenCreatePaymentLinkTypeScript` | `{"amountMinorUnits":1200,"countryCode":"NL","currencyCode":"EUR","merchantAccount":"TestMerchant","reference":"order-100"}` |
| `AdyenExpirePaymentLinkTypeScript` | `{"paymentLinkId":"PL50C5F751CED39G71"}` |

Enter payment amounts in minor units and supply exactly six digits for the BIN lookup. Use the [connector guide](../../../README.md) to find the final webhook outcome for a modification.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the example directory after the package setup above.

```sh
dexcli visualize operations.ts --flow AdyenCreatePaymentLinkTypeScript --language typescript \
  --schema-version 2.0 --lint app --json --out - --open=false
```
