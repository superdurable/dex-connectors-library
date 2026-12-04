# Qichacha enterprise basic details

The Go connector reads [API 410 企业工商信息](https://openapi.qcc.com/dataApi/410) with an exact mainland enterprise name or unified social credit code. It returns only `Name`, `CreditCode`, and registration `Status`; it discards the provider's personnel, address, and other returned fields. Qichacha documents `CreditCode` as a different identifier for Hong Kong entities, so this connector rejects non-mainland entity types.

The provider requires enterprise real-name verification, an approved application scenario, and API 410 entitlement. Qichacha lists ¥0.20 per lookup and a 20-call trial. Each retry may incur another charge, so the connector makes at most two attempts for transport failures, HTTP 429, and HTTP 5xx. The AppKey and SecretKey are held as Dex credentials. The connector sends the AppKey in the required HTTPS query parameter and an uppercase MD5 signature in the `Token` header; neither appears in a result or error.

See the [runnable Dex Flow](go/examples/enterprise-basic-details/README.md). Mock tests do not verify live authorization, billing, provider status codes, or response behavior.

The [TypeScript package](typescript/) includes a [runnable Dex Flow](typescript/examples/basic/) and Go conformance replay. Live provider authorization remains unverified.

## Python, Java, and Rust

The Python package under [python/](python/) implements the same enterprise lookup Query and includes a runnable Dex Worker example.

The [Java](java/README.md) and [Rust](rust/README.md) packages implement `getEnterpriseBasicDetails` with runnable Dex Worker examples.

## Configure the Java and Rust examples in Dex Web

Both Workers use the connection named `qichacha`. With Dex CLI 1.48.0, the Java and Rust source graphs show the application steps and report an unresolved SDK Step and its completion edge. The published Go example supplies the named connection and its released setup form. Generate that graph in a temporary directory and start Dex Web with it.

```sh
work=$(mktemp -d)
cd "$work"
export GOWORK=off
module=github.com/superdurable/dex-connectors-library/connectors/qichacha/go
go mod init example.com/qichacha-settings
go mod edit -require "$module@v0.1.0"
go mod download "$module"
cp "$(go list -m -f '{{.Dir}}' "$module")/examples/enterprise-basic-details/flow/workflow.go" .
go mod tidy
mkdir graphs
dexcli visualize workflow.go --schema-version 2.0 --lint app --open=false --json --out graphs/qichacha
dexcli dev -open=false -flow-rendering-dir "$work/graphs"
```

Open **Connectors**, select **qichacha**, and follow the authorization guide. The Rust Worker can read the saved local connection file. In a hosted project, both Workers use its configuration snapshot and resolve the credential on each attempt.
