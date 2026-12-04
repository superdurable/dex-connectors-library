# Create a Harvest resource

Configure the named `harvest` connection in Dex Web. Set `operation` to the Harvest operation name and supply its fields. Use decimal strings for resource IDs. Estimates and invoices accept a list of line items. A successful Flow returns the created record.

From the connector's TypeScript package directory, install the local package into a separate example application so both the Worker and the graph generator can resolve its manifest.

```sh
example_dir=$(mktemp -d)
npm ci
npm pack --pack-destination "$example_dir"
mkdir -p "$example_dir/examples"
cp -R examples/account-creations "$example_dir/examples/"
cd "$example_dir"
npm init -y
npm pkg set type=module
npm install ./superdurable-connector-harvest-*.tgz tsx
```

Generate the graph and start the Worker from the example application.

```sh
dexcli visualize examples/account-creations/flow.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-creation-graph
npm exec -- tsx examples/account-creations/main.ts
```
