# Retire a Typeform webhook

This Flow deletes the single webhook named by the caller and returns the remaining tags on the form. Configure the `typeform-forms` connection with a Typeform token that can read and write webhooks.

From the package directory, run `uv run python -m examples.webhook_retirement.worker` with Dex and project configuration available. Start `TypeformRetireWebhookPython` with `formId` and `tag` for the registration you intend to remove. A missing tag on the initial read fails the Flow.
