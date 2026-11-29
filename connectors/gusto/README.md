# Gusto connector

All five packages implement `getEmployee` and `listEmployees`. A lookup takes an employee UUID and returns the employee and company UUIDs, first and last name, and personal email when available. A listing takes the authorized company UUID, a positive one-based page number, and a page size from 1 to 100. Continue until a page is empty. Employee order and UUID casing match the provider response. A page containing an employee from another company selects `invalidResponse`. [Employee endpoint](https://docs.gusto.com/embedded-payroll/reference/get-v1-employees) · [Company employees endpoint](https://docs.gusto.com/app-integrations/reference/get-v1-companies-company_id-employees)

Both operations select `missing` on HTTP 404 and retry rate limits, timeouts, server errors, and transport failures. A response that echoes the access token selects an authentication defect before the connector returns fields or retries.

Create an application in the [Gusto Developer Portal](https://dev.gusto.com/) and register the exact HTTPS callback shown by Dex Web. Authorize the intended company with `employees:read`. Configure the client ID, client secret, and callback URI in the Dex connection; Dex stores rotating access and refresh tokens. The connector uses the production API origin and sends Gusto API version `2026-06-15`.

Run a Worker with the static `gusto` connection using the [Go](go/examples/employee/README.md), [Python](python/README.md), [TypeScript](typescript/README.md), [Java](java/README.md), or [Rust](rust/README.md) example. All packages replay the same [Go-recorded provider scenarios](../../conformance/connectors/gusto/scenarios.json). Live Gusto consent and reads against a company account remain unverified.
