# Supabase Python example Flows

Run `uv run python -m examples.sample_supabase.worker` from the Python package with a running Dex development server and the project configuration for the static `supabase` connection. Start the desired Flow in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `SupabaseSample` | `{"table":"projects","limit":10}` |
| `SupabaseRowLookupPython` | `{"table":"projects","column":"id","value":"1"}` |
| `SupabaseTestRowLifecyclePython` | `{"table":"projects","uniqueValue":"dex-example-unique","updatedName":"Dex renamed"}` |

Use a disposable test table from the Supabase dashboard under **Table Editor**. The example lifecycle requires text columns `external_key` and `name`, with a database unique constraint on `external_key`. Choose a fresh key for each Flow. It inserts a row, updates its name, and deletes that same row.

```sh
for flow in SupabaseRowLookupPython SupabaseTestRowLifecyclePython; do
  dexcli visualize examples/sample_supabase/lifecycle.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/sample_supabase/integration_test.py
```

The integration test simulates an insert that committed before reporting HTTP 500. A real Dex Worker retries and confirms the row by its unique key before updating and deleting it. Live Supabase operations remain unverified.
