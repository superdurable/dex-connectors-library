# DataEyes AI connector

This connector reads one public HTTPS page through the [DataEyes Web Reader API](https://doc.shuyanai.com/api-288269246), `POST https://api.shuyanai.com/v1/reader`. It requests Markdown and returns only the page title and bounded Markdown content. The input URL is never copied into the result or failure. DataEyes AI is operated by [海南数眼智能科技有限公司](https://www.shuyanai.com/).

Use a **search/reading Key** from the DataEyes console's **MCP产品 → 接入与密钥** page, as described in the [official Key guide](https://doc.shuyanai.com/doc-8441886). A model API Key is a different credential and does not work. Save the Key in Dex Web Connections and start `ReadWebPage` with an HTTPS public URL without user info, query, or fragment. Reading may consume quota; retry is limited to one additional attempt. The connector disables redirects and maps provider error codes without exposing raw messages.

Run the [example Flow](go/examples/read-web-page/) with the generated mock or a user-controlled connection. Live reading and quota behavior are unverified without a user-controlled Key.

The [TypeScript package](typescript/README.md) implements `readWebPage` and includes a [runnable Dex Flow](typescript/examples/web-reader/README.md). Its provider scenarios replay the Go-recorded contract; live provider authorization remains unverified without user-controlled credentials.

The [Python package](python/README.md) implements `readWebPage` and includes a [runnable Dex Flow](python/examples/read_web_page/README.md). Its provider scenarios replay the Go-recorded contract; live provider authorization remains unverified without user-controlled credentials.

The [Java](java/README.md) and [Rust](rust/README.md) packages implement `readWebPage` with runnable Dex Worker examples.

## Configure the Java and Rust examples in Dex Web

Both Workers use the connection named `dataeyes`. With Dex CLI 1.48.0, the Java and Rust source graphs show the application steps and report an unresolved SDK Step and its completion edge. The published Go example supplies the named connection and its released setup form. Generate that graph in a temporary directory and start Dex Web with it.

```sh
work=$(mktemp -d)
cd "$work"
export GOWORK=off
module=github.com/superdurable/dex-connectors-library/connectors/dataeyes/go
go mod init example.com/dataeyes-settings
go mod edit -require "$module@v0.1.0"
go mod download "$module"
cp "$(go list -m -f '{{.Dir}}' "$module")/examples/read-web-page/flow/workflow.go" .
go mod tidy
mkdir graphs
dexcli visualize workflow.go --schema-version 2.0 --lint app --open=false --json --out graphs/dataeyes
dexcli dev -open=false -flow-rendering-dir "$work/graphs"
```

Open **Connectors**, select **dataeyes**, and follow the authorization guide. The Rust Worker can read the saved local connection file. In a hosted project, both Workers use its configuration snapshot and resolve the credential on each attempt.
