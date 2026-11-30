# WPS 365 for Java

The Java package provides the `listFolderFiles` Query and its typed Step factory. The [example Worker](examples/io/superdurable/dexconnectors/kingsoftoffice/WpsWorker.java) binds the static `kingsoftoffice` project connection. Follow the [connection guide](../README.md) to configure APPID, APPKEY and the application's signing setting.

Start [JavaWpsListFolderFiles](examples/io/superdurable/dexconnectors/kingsoftoffice/ListFolderFilesFlow.java) with a `driveId` and `parentId`. Use `0` for the drive root. To continue, retain the same folder and supply the previous result's `nextPageToken` as `pageToken`. Each page contains file identifiers, names, types and sizes in bytes.

The Worker resolves credentials on each Step attempt. It reuses the in-memory application token until five minutes before expiry or until the selected credentials change. Enabling `requestSigningEnabled` adds KSO-1 signatures to folder requests.

From this directory with Dex running and the project connection configured:

```sh
./gradlew --include-build ../../../sdkjava wpsWorker
./gradlew --include-build ../../../sdkjava check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/kingsoftoffice/ListFolderFilesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/wps-java-folder
```

Set `DEX_FLOW_SERVICE_ADDRESS` for a Dex server outside `127.0.0.1:8801`. Integration tests use a real Dex Worker and a loopback HTTP provider.
