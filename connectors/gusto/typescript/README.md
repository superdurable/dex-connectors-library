# Gusto connector for TypeScript

This package implements `getEmployee` and `listEmployees` with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup and retry behavior. The [runnable employee Flow](examples/employee/README.md) uses the static `gusto` Dex Web connection.

Run `npm ci` and `npm run check` from this directory. Live Gusto authorization and Dex Web field rendering have not been verified.

The [company employee pagination example](examples/employee/list-flow.ts) reads one `listEmployees` page through the static `gusto` connection. It takes the authorized company UUID, a positive page number and 1–100 employees per page. A missing company selects `missing`. A response containing an employee from another company selects `invalidResponse`.

In v0.2.0 the page and page-size inputs use `SignedInteger`. Ordinary page numbers remain JavaScript numbers. Use `decodeSignedInteger(parseExactIntegerJSON(text))` to read a page beyond JavaScript's safe integer range and the [list Flow's input codec](examples/employee/list-flow.ts) to preserve it when starting a Flow. Page size remains limited to 100.
