// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.mongodb.client.*;

import io.superdurable.dexconnectors.sdk.SecretString;

import org.bson.Document;
import org.bson.types.ObjectId;

import java.time.Duration;
import java.util.*;

final class CollectionFixture implements AutoCloseable {
    final String name = "java_" + new ObjectId().toHexString();
    final String uri =
            Objects.requireNonNull(
                    System.getenv("MONGODB_CONNECTOR_TEST_URI"),
                    "MONGODB_CONNECTOR_TEST_URI is required");
    final MongoClient driver = MongoClients.create(uri);
    final MongoCollection<Document> collection =
            driver.getDatabase("connector_test").getCollection(name);

    CollectionFixture() {
        collection.insertMany(
                Arrays.asList(
                        new Document("status", "active")
                                .append("n", 3L)
                                .append("10", 1)
                                .append("2", 0),
                        new Document("status", "active")
                                .append("n", 4L)
                                .append("10", 0)
                                .append("2", 1),
                        new Document("status", "other").append("uri", uri)));
    }

    MongoDBClient client(int count, int bytes) {
        return new MongoDBClient(
                "connector_test",
                call -> new SecretString(uri),
                Duration.ofSeconds(5),
                count,
                bytes);
    }

    public void close() {
        try {
            collection.drop();
        } finally {
            driver.close();
        }
    }
}
