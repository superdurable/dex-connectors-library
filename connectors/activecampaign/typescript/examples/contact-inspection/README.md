# ActiveCampaign TypeScript contact inspection

This Flow calls `listContacts` with the static `activecampaign` Dex Web connection. It stores the contact page in a Dex Attribute and completes with the typed result. In ActiveCampaign, open Settings > Developer and copy the account API URL, ending in `/api/3`, into `baseUrl`; copy the API Key into the secret `api_key` field. Both values are required.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from this package:

```sh
npm ci
npm run example:worker
```

In another terminal with the same project configuration, start a contact page at a nonnegative offset:

```sh
npm run example:start -- 0
```

The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected. For deterministic real-Dex verification, run `npm run test:integration` against `dexcli dev`. Live ActiveCampaign authorization has not been tested.

## Strict FDG 2.0 generation

After building the package, make its own package import available to the analyzer:

```sh
npm run build
npm install --prefix examples/contact-inspection --no-save --no-package-lock --ignore-scripts .
cd examples/contact-inspection
dexcli visualize flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/activecampaign-ts-fdg --open=false
dexcli visualize resource-update.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/activecampaign-update-ts-fdg --open=false
dexcli visualize contact-membership.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/activecampaign-membership-ts-fdg --open=false
dexcli visualize resource-creation.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/activecampaign-creation-ts-fdg --open=false
dexcli visualize store-order.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/activecampaign-store-order-ts-fdg --open=false
```

The generated FDG must report `valid: true` with no diagnostics.

## Inspect accounts, tags, lists, and deal notes

The same Worker serves the following Flows. Each lists a page, selects its first record, and looks up the ID in a separate Step. An empty page completes with a null record. A retry on the detail lookup reuses the selected ID.

| Flow | Source | Input |
| --- | --- | --- |
| `ActiveCampaignAccountInspectionTypeScript` | [Account inspection](account-inspection.ts) | Optional `offset` and `limit` |
| `ActiveCampaignTagInspectionTypeScript` | [Tag inspection](tag-inspection.ts) | Optional `offset` and `limit` |
| `ActiveCampaignListInspectionTypeScript` | [List inspection](list-inspection.ts) | Optional `offset` and `limit` |
| `ActiveCampaignDealNoteInspectionTypeScript` | [DealNote inspection](deal-note-inspection.ts) | Numeric `dealId`, optional `offset` and `limit` |

Use the Worker command above and start the selected Flow in Dex Web. For the deal note Flow, supply the numeric ID of an existing ActiveCampaign deal. The query accepts a zero-based offset and a page limit of 1–100. A zero or omitted limit selects 20.

Generate an FDG for each additional Flow using its source file in place of `flow.ts` in the command above.

## Inspect relationships and commerce connections

| Flow | Input and result |
| --- | --- |
| `ActiveCampaignAccountContactInspectionTypeScript` · [AccountContactInspection](account-contact-inspection.ts) | Supply optional numeric `accountId` and `contactId` filters, plus `offset` and `limit`. Returns the first association’s ID, account, contact and job title, or a null record for an empty page. |
| `ActiveCampaignCommerceConnectionInspectionTypeScript` · [CommerceConnectionInspection](commerce-connection-inspection.ts) | Supply optional `service` and `externalId` filters of up to 250 UTF-8 bytes. Omitted or zero `offset` and `limit` use provider defaults. Returns the first matching integration’s metadata or a null record. |
| `ActiveCampaignContactAudienceTypeScript` · [ContactAudience](contact-audience.ts) | Supply a numeric `contactId` and optional membership `offset` and `limit`. The Flow saves the membership page and retrieves all applied tag IDs, including when the selected membership page is empty. |

## Inspect deals and Deep Data records

These Flows use the same Worker and named connection. Each selects the first record on the requested page and reads its detail by provider ID. An empty page completes with a null record.

| Flow | Selection |
| --- | --- |
| [ActiveCampaignDealInspectionTypeScript](deal-inspection.ts) | Optional zero-based offset and limit. A zero limit requests 20 deals. |
| [ActiveCampaignEcommerceCustomerInspectionTypeScript](ecommerce-customer-inspection.ts) | Optional `connectionId`, external store customer ID in `externalId`, buyer `email`, `offset` and `limit`. |
| [ActiveCampaignEcommerceOrderInspectionTypeScript](ecommerce-order-inspection.ts) | Optional `connectionId`, store order ID in `externalId`, buyer `email`, `offset` and `limit`. |
| [ActiveCampaignEcommerceOrderProductInspectionTypeScript](ecommerce-order-product-inspection.ts) | Optional numeric `orderId` selects order-specific line items. Leave it empty for the global product collection. Both accept optional `offset` and `limit`. |

For Deep Data reads, omitted or zero pagination values use the provider defaults. Limits above 100 select the validation branch. Order and deal monetary amounts stay in minor currency units. Product quantities are nonnegative integers.

## Delete one resource

The Worker also registers [ActiveCampaignResourceDeletionTypeScript](resource-deletion.ts). Starting this Flow deletes the selected resource from the connected account. Supply `resourceId` as a numeric string and set `resource` to `account`, `accountContact`, `connection`, `deal`, `ecommerceCustomer`, or `tag`. For `accountContact`, use the association ID. For `tag`, the operation deletes the tag definition across contacts. The Flow returns the selected provider ID after confirmation.

## Update a CRM field

The Worker registers [ActiveCampaignResourceUpdateTypeScript](resource-update.ts). Supply `resource` and its `replacement` value. Use the numeric ActiveCampaign `resourceId` for updates. The email upsert uses the replacement email as its identity. For a deal note supply the deal ID in `resourceId` and the note ID in `noteId`.

| Resource | Replacement applied by the example |
| --- | --- |
| `account` | Account name |
| `accountContact` | Job title on the account-contact association |
| `connection` | Ecommerce connection name |
| `contact` | Contact first name |
| `contactByEmail` | Create or update the contact at this email |
| `deal` | Deal title |
| `dealNote` | Complete deal note text |
| `ecommerceCustomer` | External store customer ID |
| `tag` | Tag name and the supplied `tagDescription`. A blank description clears it |

The Flow returns a Dex receipt with the provider object ID and call identity. The connector sends the same fields when a Step retries.

The [contact membership Flow](contact-membership.ts) accepts `action`, `contactId`, and `targetId`. Use `applyTagToContact` or `removeTagFromContact` with a tag ID, and `subscribeContactToList` or `unsubscribeContactFromList` with a list ID. The Flow returns the mutation receipt. An existing matching subscription completes after the membership read. An absent membership also satisfies unsubscribe.

The [resource creation Flow](resource-creation.ts) takes one typed input for an account, account-contact association, connection, deal, deal note, ecommerce customer, or tag. It returns the confirmed provider ID in the receipt. After a lost response, the connector reads back any recorded ID and bounds possible duplicate sends with the Step’s send cap.

The [store order Flow](store-order.ts) upserts by connection ID and store order ID. Send amounts as decimal strings in major currency units. Omit line items to use the provider default or supply an empty collection to replace the lines with an empty list. The Flow returns the receipt after ActiveCampaign confirms the connection, store order ID, and email.
