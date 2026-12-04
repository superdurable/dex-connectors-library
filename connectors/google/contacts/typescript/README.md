# Google Contacts TypeScript connector

This package implements `listContacts`, `getContact`, and `createContact` through the [Google People API](https://developers.google.com/people/api/rest). Use a static `google-contacts` Dex Web connection authorized with the `contacts` OAuth scope. The [list Flow](examples/contacts/README.md) and [creation Flow](examples/creation/README.md) are runnable examples.

The list operation uses a fixed names and email field mask and returns one page. The get operation accepts a `people/{id}` resource name. Create requires `givenName` and accepts optional `familyName` and `emailAddress`. Because Google has no create-contact idempotency key, the Mutation uses a durable single-dispatch fence that counts possible sends. An unknown outcome is resent until the send cap (`maxSends`, default 3), a saved resource name is read back instead of resent, a 2xx is never resent, and a definite refusal is never resent. An `uncertain` result, at the send cap or after a 2xx without a usable resource name, requires inspecting Contacts before creating another.

Version 0.3.0 adds `getContactRevision`, `updateContact`, and `deleteContact`. The [contact maintenance example](examples/contacts/README.md#update-and-delete-a-disposable-contact) reads the CONTACT source etag and uses the same connection for the guarded update and deletion.

Run `npm ci` and `npm run check`. Live Google OAuth and API behavior have not been verified in this checkout.
