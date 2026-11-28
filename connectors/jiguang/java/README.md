# Jiguang JPush Java connector

Read the application tag names in provider order. The [example Flow](examples/io/superdurable/dexconnectors/jiguang/ListApplicationTagsFlow.java) uses the static `jiguang` connection and completes on `listed`.

Set `JIGUANG_APP_KEY` and `JIGUANG_MASTER_SECRET` in the Worker environment using the [connection guide](../README.md). `JIGUANG_BASE_URL` can select a trusted proxy. Applications with a loaded Dex project can use `JiguangClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew jiguangWorker`. Start `JavaJiguangListApplicationTags` with input `{}`.

Run `./gradlew test dexDevTest` to replay provider responses and verify the example across a Dex retry.
