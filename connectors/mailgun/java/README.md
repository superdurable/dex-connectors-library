# Mailgun connector for Java

The Java Worker registers three Flows. `JavaMailgunListDomains` reads an account page, `JavaMailgunGetEvents` reads delivery events for a sending domain, and `JavaMailgunSendMessage` queues a text or HTML email. A confirmed send returns Mailgun’s message ID. A retry after an ambiguous response can deliver a duplicate. The connector stops sending at the configured send cap and returns `uncertain` if it has no confirmation.

Configure the named `mailgun` connection using the [Mailgun setup guide](../README.md). Set up the [Java hosted project environment](../../../sdkjava/README.md) for the Worker. Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address. From this directory, run the Worker.

```sh
./gradlew --include-build ../../../sdkjava mailgunWorker
```

With Dex running, replay the Go scenarios and run all three Flows against a loopback Mailgun fixture.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

Render a Flow Definition Graph for each example.

```sh
for flow in examples/io/superdurable/dexconnectors/mailgun/*Flow.java; do
  dexcli visualize "$flow" --language java --schema-version 2.0 --lint app --json --open=false --out "/tmp/$(basename "$flow" .java)"
done
```

Dex CLI resolves the start form from each Java source file. Its static graph reports an unresolved SDK Step and an unreachable completion Step because the factory and its branch wiring span files. The Worker integration tests execute both Steps.
