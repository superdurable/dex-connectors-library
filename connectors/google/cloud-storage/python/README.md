# Google Cloud Storage connector for Python

The Python package implements all ten operations in the [connector manifest](../connector.yaml). The [bucket and object](examples/objects/README.md), [download](examples/download/README.md), and [upload](examples/upload/README.md) Flows use the static `google-cloud-storage` Dex Web connection. See the [connector guide](../README.md) for OAuth setup and operation behavior.

Starting in 0.3.0, custom connection bindings must supply the seven added operations. Bindings constructed by the package's connection factories include them automatically.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live Google authorization, Cloud Storage API calls, and Dex Web field rendering have not been verified in this checkout.
