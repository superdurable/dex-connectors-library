// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.mongodb.*;

import io.superdurable.dexconnectors.sdk.*;

import org.bson.*;
import org.junit.jupiter.api.Test;

import java.time.Duration;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

class DocumentReadTest {
    static ObjectNode json(String text) throws Exception {
        return (ObjectNode) MongoDBClient.JSON.readTree(text);
    }

    static Call call(String operation) {
        return Call.create(
                CallId.of(UUID.randomUUID().toString()),
                new ConnectionRef("mongodb", "mongodb"),
                new OperationRef("mongodb", operation),
                null,
                1);
    }

    @Test
    void rejectsInvalidPipelinesBeforeCredentials() throws Exception {
        AtomicInteger resolved = new AtomicInteger();
        MongoDBClient client =
                new MongoDBClient(
                        "db",
                        call -> {
                            resolved.incrementAndGet();
                            return new SecretString("invalid");
                        });
        for (String stage :
                Arrays.asList(
                        "{\"$out\":\"x\"}",
                        "{\"$lookup\":{\"pipeline\":[{\"$merge\":\"out\"}]}}",
                        "{\"$match\":{\"$where\":1}}",
                        "{\"$count\":1,\"$limit\":1}",
                        "{\"$foo\":true}",
                        "{\"$match\":{\"id\":{\"$oid\":\"bad\"}}}")) {
            assertEquals(
                    "defect",
                    client.aggregateDocuments()
                            .invoke(
                                    call("aggregateDocuments"),
                                    new AggregateDocumentsInput(
                                            "orders", Arrays.asList(json(stage))))
                            .getBranch());
        }
        ObjectNode large = MongoDBClient.JSON.createObjectNode();
        large.putObject("$match").put("v", String.join("", Collections.nCopies(11000, "<")));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        PreparedRead.aggregate(
                                new AggregateDocumentsInput(
                                        "orders", Collections.singletonList(large)),
                                1));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        PreparedRead.aggregate(
                                new AggregateDocumentsInput(
                                        "orders", Collections.nCopies(21, json("{\"$limit\":2}"))),
                                2));
        assertEquals(0, resolved.get());
        assertThrows(
                IllegalArgumentException.class, () -> new MongoDBClient("bad.db", call -> null));
        assertThrows(
                IllegalArgumentException.class,
                () -> new MongoDBClient("db", call -> null, Duration.ofSeconds(1), 1001, 50));
    }

    @Test
    void sortsStageFieldsAndPreservesExtendedJsonTypes() throws Exception {
        PreparedRead req =
                PreparedRead.aggregate(
                        new AggregateDocumentsInput(
                                "orders",
                                Arrays.asList(
                                        json("{\"$match\":{\"n\":{\"$numberLong\":\"3\"}}}"),
                                        json("{\"$sort\":{\"2\":1,\"10\":1}}"))),
                        3);
        assertEquals(
                Arrays.asList("10", "2"),
                new ArrayList<>(req.pipeline.get(1).getDocument("$sort").keySet()));
        assertEquals(new BsonInt64(3), req.pipeline.get(0).getDocument("$match").get("n"));
        assertEquals(new BsonInt64(4), req.pipeline.get(2).get("$limit"));
    }

    @Test
    void classifiesCommandAndConnectionFailures() throws Exception {
        MongoDBClient client = new MongoDBClient("db", call -> new SecretString("invalid"));
        DocumentRead<?> operation = (DocumentRead<?>) client.aggregateDocuments();
        MongoCommandException rejected =
                new MongoCommandException(
                        BsonDocument.parse("{ok:0,code:13,errmsg:'no'}"), new ServerAddress());
        assertEquals("providerRejected", operation.classify(rejected).getBranch());
        MongoCommandException timeout =
                new MongoCommandException(
                        BsonDocument.parse(
                                "{ok:0,code:1,codeName:'MaxTimeMSExpired',errmsg:'timeout'}"),
                        new ServerAddress());
        assertEquals(FailureKind.TRANSPORT, operation.classify(timeout).getFailure().getKind());
        rejected.addLabel("RetryableReadError");
        assertEquals(FailureKind.AVAILABILITY, operation.classify(rejected).getFailure().getKind());
        rejected.addLabel("NetworkTimeoutError");
        assertEquals(FailureKind.TRANSPORT, operation.classify(rejected).getFailure().getKind());
        assertEquals(
                FailureKind.AUTHENTICATION,
                client.findDocuments()
                        .invoke(call("findDocuments"), new FindDocumentsInput("orders", null))
                        .getFailure()
                        .getKind());
        MongoDBClient absent =
                new MongoDBClient(
                        "db",
                        call -> {
                            throw new java.io.IOException("unavailable");
                        });
        assertEquals(
                FailureKind.TRANSPORT,
                absent.findDocuments()
                        .invoke(call("findDocuments"), new FindDocumentsInput("orders", null))
                        .getFailure()
                        .getKind());
    }
}
