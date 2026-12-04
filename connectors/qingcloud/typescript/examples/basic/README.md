# Qingcloud TypeScript example

This runnable Flow calls `describeZones` with static connection name `qingcloud` and persists the provider result in a Dex Attribute. Configure the connection through Dex Web, start `dexcli dev -open=false`, then run `npm run example:worker` and `npm run example:start -- '{}'` in separate terminals. Credentials remain outside Flow input and state. Optional provider rejection branches are unwired.

## Generate the Flow Definition Graph

From the TypeScript package directory, install the local package archive into a temporary application. The analyzer reads the DescribeZones factory metadata from the installed package.

```sh
npm ci
app_dir=$(mktemp -d)
npm pack --pack-destination "$app_dir"
cp examples/basic/flow.ts "$app_dir/flow.ts"
(cd "$app_dir" && npm init -y >/dev/null && npm install ./superdurable-connector-qingcloud-*.tgz typescript@5)
dexcli visualize "$app_dir/flow.ts" --language typescript --typescript-compiler "$app_dir/node_modules/typescript" --schema-version 2.0 --lint app --json --open=false --out "$app_dir/describe-zones"
```
