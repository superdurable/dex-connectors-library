# Bitbucket Python resource Flows

Set up a Dex Web connection named `bitbucket` using the [connector guide](../../../README.md#authentication-and-configuration). From the Python package directory, run `uv run python -m examples.resource_read.worker` with the project connection environment and a running Dex server. In Dex Web, start `BitbucketResourceRead` with a workspace slug to list repositories.

The Worker also serves the [management operation Flows](operations.py). Start `BitbucketListBranchesPython` with the workspace and repository slugs from a Bitbucket repository URL. To read a pull request, start `BitbucketGetPullRequestPython` with those slugs and the numeric `pullRequestId` from the pull request URL. Write Flows use the same connection with the required repository or pull request permissions.
