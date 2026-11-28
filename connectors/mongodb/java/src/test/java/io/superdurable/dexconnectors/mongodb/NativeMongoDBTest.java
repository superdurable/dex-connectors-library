// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import static io.superdurable.dexconnectors.mongodb.DocumentReadTest.*;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;

import org.junit.jupiter.api.*;

import java.util.*;

@Tag("native-mongodb")
class NativeMongoDBTest {
    @Test
    void exercisesBoundedNativeCursors() throws Exception {
        try (CollectionFixture fixture = new CollectionFixture()) {
            MongoDBClient client = fixture.client(1, 4096);
            QueryAttempt<DocumentSet> found =
                    client.findDocuments()
                            .invoke(
                                    call("findDocuments"),
                                    new FindDocumentsInput(
                                            fixture.name, json("{\"n\":{\"$numberLong\":\"3\"}}")));
            assertEquals("found", found.getBranch());
            assertEquals(
                    "3",
                    found.getValue().documents.get(0).path("n").path("$numberLong").textValue());
            assertEquals(
                    "truncated",
                    client.findDocuments()
                            .invoke(
                                    call("findDocuments"),
                                    new FindDocumentsInput(
                                            fixture.name, json("{\"status\":\"active\"}")))
                            .getBranch());
            AggregateDocumentsInput sorted =
                    new AggregateDocumentsInput(
                            fixture.name,
                            Arrays.asList(
                                    json("{\"$match\":{\"status\":\"active\"}}"),
                                    json("{\"$sort\":{\"2\":1,\"10\":1}}"),
                                    json("{\"$project\":{\"_id\":0,\"n\":1}}")));
            QueryAttempt<DocumentSet> prefix =
                    client.aggregateDocuments().invoke(call("aggregateDocuments"), sorted);
            assertEquals("truncated", prefix.getBranch());
            assertEquals(
                    json("{\"n\":{\"$numberLong\":\"4\"}}"), prefix.getValue().documents.get(0));
            QueryAttempt<DocumentSet> limited =
                    fixture.client(2, 2)
                            .aggregateDocuments()
                            .invoke(call("aggregateDocuments"), sorted);
            assertEquals("truncated", limited.getBranch());
            assertTrue(limited.getValue().documents.isEmpty());
            QueryAttempt<DocumentSet> rejected =
                    client.aggregateDocuments()
                            .invoke(
                                    call("aggregateDocuments"),
                                    new AggregateDocumentsInput(
                                            fixture.name,
                                            Collections.singletonList(json("{\"$count\":1}"))));
            assertEquals("providerRejected", rejected.getBranch());
            QueryAttempt<DocumentSet> echoed =
                    client.findDocuments()
                            .invoke(
                                    call("findDocuments"),
                                    new FindDocumentsInput(
                                            fixture.name, json("{\"status\":\"other\"}")));
            assertEquals("defect", echoed.getBranch());
            assertTrue(echoed.getValue().documents.isEmpty());
            assertFalse(echoed.getFailure().getMessage().contains(fixture.uri));
        }
    }
}
