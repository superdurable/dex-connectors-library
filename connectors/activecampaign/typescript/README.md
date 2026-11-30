# ActiveCampaign TypeScript connector

The package supports the listing and lookup queries for contacts, accounts, contact tags, mailing lists, and deal notes. It also reads account-contact associations, a contact’s list memberships and applied tags, and Deep Data commerce connections. It implements all 25 queries declared by the Go connector, including CRM deals and Deep Data customers, orders and line items. Each port replays its provider requests, retry decisions, branches, and projected metadata against the Go recordings. TypeScript accepts counts within the safe integer range.

The [resource update Flow](examples/contact-inspection/resource-update.ts) runs the contact email upsert and eight field-update Mutations. Each operation returns a receipt containing the confirmed ActiveCampaign ID. Omitted optional fields keep their current values.

Six deletion Mutations accept a numeric ActiveCampaign ID. They cover accounts, account-contact associations, commerce connections, deals, ecommerce customers, and tags. The runnable [resource deletion Flow](examples/contact-inspection/resource-deletion.ts) deletes one selected resource and returns its provider ID.

Sign in to [ActiveCampaign](https://www.activecampaign.com/login), open Settings > Developer, and copy the account API URL into `baseUrl` and the API Key into the Dex Web connection secret. The package sends the key only in the `Api-Token` header. The [connector README](../README.md) describes operation inputs and defaults; [contact inspection](examples/contact-inspection/README.md) is the runnable example.

Live ActiveCampaign authorization and responses have not been verified locally. Package release is independent of the Go and Python releases.

Monetary values are signed integer minor units. Order totals, product prices, counts and quantities must fit JavaScript’s safe integer range. Deal amounts support the full signed 64-bit range. Use the exported `exactIntegerJSONCodec` at Flow boundaries to preserve larger integer tokens. The connector selects `invalidResponse` when it cannot represent the provider value exactly.

The [contact membership Flow](examples/contact-inspection/contact-membership.ts) accepts `action`, `contactId`, and `targetId`. Use `applyTagToContact` or `removeTagFromContact` with a tag ID, and `subscribeContactToList` or `unsubscribeContactFromList` with a list ID. The Flow returns the mutation receipt. An existing matching subscription completes after the membership read. An absent membership also satisfies unsubscribe.

The [resource creation Flow](examples/contact-inspection/resource-creation.ts) takes one typed input for an account, account-contact association, connection, deal, deal note, ecommerce customer, or tag. It returns the confirmed provider ID in the receipt. After a lost response, the connector reads back any recorded ID and bounds possible duplicate sends with the Step’s send cap.

The [store order Flow](examples/contact-inspection/store-order.ts) upserts by connection ID and store order ID. Send amounts as decimal strings in major currency units. Omit line items to use the provider default or supply an empty collection to replace the lines with an empty list. The Flow returns the receipt after ActiveCampaign confirms the connection, store order ID, and email.
