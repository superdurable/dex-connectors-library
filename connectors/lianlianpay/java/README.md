# LianLianPay for Java

The [payment status Worker](examples/io/superdurable/dexconnectors/lianlianpay/LianLianPayWorker.java) runs `JavaLianLianPayQueryPaymentStatus` on the static `lianlianpay` connection. Configure the merchant ID and RSA private key using the [connection guide](../README.md). Start the Flow with a `merchantOrderId`. The result contains the matching order ID and its processing status.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew lianlianpayWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/lianlianpay/QueryPaymentStatusFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/lianlianpay-java-flow
```
