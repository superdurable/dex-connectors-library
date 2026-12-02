# GitLab Flows (Python)

The Worker registers project lookup from `flow.py` and issue, release, repository tree, and user project examples from `operations.py`. Configure the static `gitlab` Dex Web connection as described in the [authorization guide](../../../README.md#authorization). Start the Worker with `uv run python -m examples.gitlab_lookup.worker` from the Python package directory and supply the desired Flow’s operation input.

Generate and lint a Flow’s FDG 2.0 graph from the Python package directory.

```sh
dexcli visualize examples/gitlab_lookup/operations.py --flow GitLabDeleteReleasePython --schema-version 2.0 --lint app --json --python .venv/bin/python --out /tmp/gitlab-python-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/gitlab_lookup`. The tests use a real Dex Worker and local provider fixtures, including a release deletion that confirms absence on retry. Live GitLab authorization and API calls have not been verified.
