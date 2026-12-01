# PostHog Python connector

The Python package implements all six operations in the
[PostHog connector contract](../README.md). Configure the PostHog project
token for event capture and a personal API key with `insight:read` for listing.

The runnable examples in `examples/event_capture` and `examples/insight_list`
use the static `posthog` connection. Event capture fixes its timestamp so
retries keep the same provider UUID. The [profile activity example](examples/event_capture/README.md)
captures an alias, sets a person property, and sends page and screen events.
The examples run against a real Dex Worker in integration tests using simulated
PostHog responses. Live authorization and ingestion remain unverified.

Use `new_create_alias_step`, `new_identify_person_step`, `new_track_page_view_step`,
and `new_track_screen_view_step` for typed event Steps. Pass all six operations
as keyword arguments when using `new_connection_with_operations`.
`posthogmock.Mock` provides scripted defaults for all six operations.
