# Google Contacts Python connector

The Python package implements `listContacts`, `getContact`, and `createContact` from the [Google People API](https://developers.google.com/people/api/rest). It uses the static `google-contacts` Dex Web connection and the manifest OAuth scope `contacts`.

The [runnable list Flow](examples/contacts/README.md) starts with `ListContactsInput()` and persists one contact page. The [creation Flow](examples/creation/README.md) exercises `createContact`. The create operation requires `given_name`; its single-dispatch fence counts possible sends. An unknown outcome is resent until the send cap (`max_sends`, default 3), a saved resource name is read back instead of resent, a 2xx is never resent, and a definite refusal is never resent. If the outcome is still unknown at the cap, or a 2xx carries no usable resource name, the operation selects `uncertain`; inspect Contacts before trying again.

Version 0.3.0 adds `getContactRevision`, `updateContact`, and `deleteContact`. The [contact maintenance example](examples/contacts/README.md#update-and-delete-a-disposable-contact) reads the CONTACT source etag and uses the same connection for the guarded update and deletion.

Run `uv sync --group dev` and `uv run pytest`. Live Google OAuth and API behavior have not been verified in this checkout.
