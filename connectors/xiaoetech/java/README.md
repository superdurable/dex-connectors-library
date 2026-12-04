# XiaoeTech for Java

The [root goods categories Worker](examples/io/superdurable/dexconnectors/xiaoetech/XiaoeTechWorker.java) runs `JavaXiaoeTechListRootGoodsCategories` on the static `xiaoetech` connection. Configure the application ID, client ID and secret key using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains each root category’s ID, title and child-category flag.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew xiaoetechWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/xiaoetech/ListRootGoodsCategoriesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/xiaoetech-java-flow
```
