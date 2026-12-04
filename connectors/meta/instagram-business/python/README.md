# Instagram Business Python connector

`listMedia` reads one page of Instagram professional account media through a static Dex `instagram-business` connection. See the [connector guide](../README.md) and the [runnable Python Flow](examples/media_list/README.md). Go-recorded provider scenarios are replayed by `tests/test_conformance.py`. Live Meta authorization remains unverified.

`getAccount` returns the public ID, username and media count. `getMedia` reads one media object and returns its ID, caption, type, timestamp and permalink. The [account media Flow](examples/media_list/account_media.py) uses both queries with `listMedia`.
