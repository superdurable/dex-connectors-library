# Buffer Python connector

Install with `pip install dex-connector-buffer==0.2.0`. The package requires
`dex-connectors-sdk>=0.12.0,<1` and `dex-python-sdk>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Organization and channel | `new_list_organizations_step`, `new_list_channels_step`, `new_get_channel_step` |
| Idea | `new_create_idea_step`, `new_list_ideas_step` |
| Post | `new_get_post_step`, `new_list_posts_step`, `new_create_post_step`, `new_create_scheduled_post_step`, `new_publish_post_now_step`, `new_edit_post_step`, `new_delete_post_step` |

Pass `end_cursor` back as `after` when `has_next_page` is true. For post
edits, use `assets=None` to preserve attached media or `assets=()` to send
an empty replacement list.
Idea and post creation use bounded dispatch and select `uncertain` when
Buffer may have processed all allowed sends. Set `max_sends` on a creation
Step to control its send cap. See the [operation contract](../README.md).

Supply all 12 operation bindings if you call `new_connection_with_operations`
directly. The generated `buffermock.Mock` supplies manifest defaults.

Configure the private `buffer` connection and run the
[example Worker](examples/channel_read/README.md). Run `uv run pytest tests`
for Go-recorded conformance. With `DEX_FLOW_SERVICE_ADDRESS` set to the
gRPC address of a running `dexcli dev`, run
`uv run pytest examples/channel_read/*integration_test.py` for real Dex
integration against synthetic Buffer responses.
