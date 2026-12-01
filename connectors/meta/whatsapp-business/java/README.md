# WhatsApp Business for Java

Configure the `whatsapp-business` connection in Dex Web using the [connector authorization guide](../README.md). Supply the project configuration and `DEX_FLOW_SERVICE_ADDRESS` to the Worker. Start it with `./gradlew whatsAppWorker`.

Start the [JavaWhatsAppListPhoneNumbers Flow](examples/io/superdurable/dexconnectors/whatsappbusiness/ListPhoneNumbersFlow.java) with the numeric `businessAccountId`. For subsequent pages pass the previous page's `nextCursor` as `after`. The Flow returns registered phone-number IDs, display numbers and verified names.

Run `./gradlew check` to replay Go provider scenarios. With Dex running, `./gradlew dexDevTest` starts the Worker and verifies pagination and recovery from a 503 against a simulated Graph API. Live Meta authorization and account access remain unverified for this Java operation.
