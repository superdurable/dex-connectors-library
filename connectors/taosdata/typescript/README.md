# TDengine Cloud TypeScript connector

Use `listDatabases` through the named Dex connection in [`examples/basic`](examples/basic). The package replays the Go provider scenarios; live provider authorization has not been verified.

The connection accepts lowercase instance hostnames under `.cloud.tdengine.com` or `.cloud.taosdata.com`, including nested regional subdomains. Provide only the HTTPS origin. A custom port, path, user information, or an unrelated domain fails credential validation before any request. Rows containing the connection token or instance origin or exceeding the documented UTF-8 byte limits select `invalidResponse`.

The TypeScript result exposes `tableCount` as a JavaScript number. A count above `Number.MAX_SAFE_INTEGER` selects `invalidResponse` to preserve exact results.
