# ActiveCampaign Python contact inspection

This runnable Flow calls `listContacts` using the static `activecampaign` connection, stores the page in an Attribute, and completes with the typed result. Sign in at https://www.activecampaign.com/login, open Settings > Developer, copy the account API URL ending in `/api/3` into `baseUrl`, and save the user-specific API Key in the secret field. Blank `baseUrl` is invalid; blank timeout and response-size fields use their displayed defaults.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from `connectors/activecampaign/python`:

```bash
uv run python -m examples.contact_inspection.worker
```

Start Flow type `ActiveCampaignContactInspection` with a unique Flow ID and input `{"offset":0,"limit":20}`. The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected.

## Inspect accounts, tags, lists, and deal notes

The same Worker serves the following Flows. Each lists a page, selects its first record, and looks up the ID in a separate Step. An empty page completes with a null record. A retry on the detail lookup reuses the selected ID.

| Flow | Source | Input |
| --- | --- | --- |
| `ActiveCampaignAccountInspectionPython` | [Account inspection](account_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignTagInspectionPython` | [Tag inspection](tag_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignListInspectionPython` | [List inspection](list_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignDealNoteInspectionPython` | [DealNote inspection](deal_note_inspection.py) | Numeric `dealId`, optional `offset` and `limit` |

Use the Worker command above and start the selected Flow in Dex Web. For the deal note Flow, supply the numeric ID of an existing ActiveCampaign deal. The query accepts a zero-based offset and a page limit of 1–100. A zero or omitted limit selects 20.

From the Python package directory, run `uv run pytest examples/contact_inspection/integration_test.py` with `DEX_FLOW_SERVICE_ADDRESS` set to a running Dex service. Generate an FDG 2.0 graph with the package interpreter.

```sh
uv run dexcli visualize examples/contact_inspection/account_inspection.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-account-python --open=false
uv run dexcli visualize examples/contact_inspection/resource_update.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-update-python --open=false
uv run dexcli visualize examples/contact_inspection/contact_membership.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-membership-python --open=false
uv run dexcli visualize examples/contact_inspection/resource_creation.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-creation-python --open=false
uv run dexcli visualize examples/contact_inspection/store_order.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-store-order-python --open=false
```

## Inspect relationships and commerce connections

| Flow | Input and result |
| --- | --- |
| `ActiveCampaignAccountContactInspectionPython` · [AccountContactInspection](account_contact_inspection.py) | Supply optional numeric `accountId` and `contactId` filters, plus `offset` and `limit`. Returns the first association’s ID, account, contact and job title, or a null record for an empty page. |
| `ActiveCampaignCommerceConnectionInspectionPython` · [CommerceConnectionInspection](commerce_connection_inspection.py) | Supply optional `service` and `externalId` filters of up to 250 UTF-8 bytes. Omitted or zero `offset` and `limit` use provider defaults. Returns the first matching integration’s metadata or a null record. |
| `ActiveCampaignContactAudiencePython` · [ContactAudience](contact_audience.py) | Supply a numeric `contactId` and optional membership `offset` and `limit`. The Flow saves the membership page and retrieves all applied tag IDs, including when the selected membership page is empty. |

## Inspect deals and Deep Data records

These Flows use the same Worker and named connection. Each selects the first record on the requested page and reads its detail by provider ID. An empty page completes with a null record.

| Flow | Selection |
| --- | --- |
| [ActiveCampaignDealInspectionPython](deal_inspection.py) | Optional zero-based offset and limit. A zero limit requests 20 deals. |
| [ActiveCampaignEcommerceCustomerInspectionPython](ecommerce_customer_inspection.py) | Optional `connectionId`, external store customer ID in `externalId`, buyer `email`, `offset` and `limit`. |
| [ActiveCampaignEcommerceOrderInspectionPython](ecommerce_order_inspection.py) | Optional `connectionId`, store order ID in `externalId`, buyer `email`, `offset` and `limit`. |
| [ActiveCampaignEcommerceOrderProductInspectionPython](ecommerce_order_product_inspection.py) | Optional numeric `orderId` selects order-specific line items. Leave it empty for the global product collection. Both accept optional `offset` and `limit`. |

For Deep Data reads, omitted or zero pagination values use the provider defaults. Limits above 100 select the validation branch. Order and deal monetary amounts stay in minor currency units. Product quantities are nonnegative integers.

## Delete one resource

The Worker also registers [ActiveCampaignResourceDeletionPython](resource_deletion.py). Starting this Flow deletes the selected resource from the connected account. Supply `resourceId` as a numeric string and set `resource` to `account`, `accountContact`, `connection`, `deal`, `ecommerceCustomer`, or `tag`. For `accountContact`, use the association ID. For `tag`, the operation deletes the tag definition across contacts. The Flow returns the selected provider ID after confirmation.

## Update a CRM field

The Worker registers [ActiveCampaignResourceUpdatePython](resource_update.py). Supply `resource` and its `replacement` value. Use the numeric ActiveCampaign `resourceId` for updates. The email upsert uses the replacement email as its identity. For a deal note supply the deal ID in `resourceId` and the note ID in `noteId`.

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

The [contact membership Flow](contact_membership.py) accepts `action`, `contactId`, and `targetId`. Use `applyTagToContact` or `removeTagFromContact` with a tag ID, and `subscribeContactToList` or `unsubscribeContactFromList` with a list ID. The Flow returns the mutation receipt. An existing matching subscription completes after the membership read. An absent membership also satisfies unsubscribe.

The [resource creation Flow](resource_creation.py) takes one typed input for an account, account-contact association, connection, deal, deal note, ecommerce customer, or tag. It returns the confirmed provider ID in the receipt. After a lost response, the connector reads back any recorded ID and bounds possible duplicate sends with the Step’s send cap.

The [store order Flow](store_order.py) upserts by connection ID and store order ID. Send amounts as decimal strings in major currency units. Omit line items to use the provider default or supply an empty collection to replace the lines with an empty list. The Flow returns the receipt after ActiveCampaign confirms the connection, store order ID, and email.
