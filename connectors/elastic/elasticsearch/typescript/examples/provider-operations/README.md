# Elasticsearch TypeScript Flows

The [package README](../../README.md) links each typed Flow. Run the Worker with `npm run example:worker` from the package directory. For FDG 2.0, run the following commands from the TypeScript package directory. The analyzer reads the connector manifest from the installed npm package.

```sh
npm ci
consumer_dir="$(mktemp -d)"
archive="$(npm pack --silent --pack-destination "$consumer_dir" | tail -n 1)"
npm install --prefix "$consumer_dir" "$consumer_dir/$archive"
cp -R examples "$consumer_dir/examples"
for source in "$consumer_dir"/examples/provider-operations/*-flow.ts; do
  dexcli visualize "$source" --language typescript --typescript-compiler "$PWD/node_modules/typescript" --schema-version 2.0 --lint app --open=false --json --out "$consumer_dir/$(basename "$source" .ts)"
done
```
