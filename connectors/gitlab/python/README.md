# GitLab connector for Python

The `dex-connector-gitlab` package implements all 16 operations in the [connector manifest](../connector.yaml). Use the [operation table](../README.md#operations) for inputs, outputs, and branches, and the [runnable examples](examples/gitlab_lookup/README.md) for the operation-specific Python Step factories.

Create a Dex Web connection named `gitlab` using the [authorization guide](../README.md#authorization). The Worker resolves its token for each attempt and sends it in the `PRIVATE-TOKEN` header.

Run `uv run pytest tests` for Go-recorded conformance, input validation, and mock checks. The [example tests](examples/gitlab_lookup/README.md) exercise project lookup and the added operations through a real Dex Worker with local provider fixtures. Live GitLab authorization and operation calls have not been verified.
