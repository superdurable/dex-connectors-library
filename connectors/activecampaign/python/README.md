# ActiveCampaign Python connector

The package supports the listing and lookup queries for contacts, accounts, contact tags, mailing lists, and deal notes. It also reads account-contact associations, a contact’s list memberships and applied tags, and Deep Data commerce connections. It implements all 25 queries declared by the Go connector, including CRM deals and Deep Data customers, orders and line items. Each port replays its provider requests, retry decisions, branches, and projected metadata against the Go recordings.

The [resource update Flow](examples/contact_inspection/resource_update.py) runs the contact email upsert and eight field-update Mutations. Each operation returns a receipt containing the confirmed ActiveCampaign ID. Omitted optional fields keep their current values.

Six deletion Mutations accept a numeric ActiveCampaign ID. They cover accounts, account-contact associations, commerce connections, deals, ecommerce customers, and tags. The runnable [resource deletion Flow](examples/contact_inspection/resource_deletion.py) deletes one selected resource and returns its provider ID.

Sign in to [ActiveCampaign](https://www.activecampaign.com/login), open Settings > Developer, and copy the account-specific API URL into `baseUrl` and your API Key into the Dex connection secret. See [the connector README](../README.md) and [the runnable example](examples/contact_inspection/README.md).

The [contact membership Flow](examples/contact_inspection/contact_membership.py) accepts `action`, `contactId`, and `targetId`. Use `applyTagToContact` or `removeTagFromContact` with a tag ID, and `subscribeContactToList` or `unsubscribeContactFromList` with a list ID. The Flow returns the mutation receipt. An existing matching subscription completes after the membership read. An absent membership also satisfies unsubscribe.

The [resource creation Flow](examples/contact_inspection/resource_creation.py) takes one typed input for an account, account-contact association, connection, deal, deal note, ecommerce customer, or tag. It returns the confirmed provider ID in the receipt. After a lost response, the connector reads back any recorded ID and bounds possible duplicate sends with the Step’s send cap.

The [store order Flow](examples/contact_inspection/store_order.py) upserts by connection ID and store order ID. Send amounts as decimal strings in major currency units. Omit line items to use the provider default or supply an empty collection to replace the lines with an empty list. The Flow returns the receipt after ActiveCampaign confirms the connection, store order ID, and email.
