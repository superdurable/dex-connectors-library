// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.databind.node.ObjectNode;
import com.mongodb.*;
import com.mongodb.client.*;

import io.superdurable.dexconnectors.sdk.*;

import org.bson.*;
import org.bson.json.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.TimeUnit;

abstract class DocumentRead<I> implements Query<I, DocumentSet> {
    private static final JsonWriterSettings EXTENDED_JSON =
            JsonWriterSettings.builder().outputMode(JsonMode.EXTENDED).build();
    private final MongoDBClient client;
    private final String operation, success;
    private final QueryDefinition definition;

    DocumentRead(MongoDBClient client, String operation, String success) {
        this.client = client;
        this.operation = operation;
        this.success = success;
        definition = MongoDBClient.definition(operation, QueryDefinition.class);
        definition.validate();
    }

    abstract PreparedRead prepare(I input);

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<DocumentSet> invoke(Call call, I input) throws InterruptedException {
        PreparedRead selection;
        try {
            selection = prepare(input);
        } catch (IllegalArgumentException | BSONException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid MongoDB document query");
        }
        SecretString credential;
        try {
            credential = client.credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            return retry(FailureKind.TRANSPORT);
        }
        if (credential == null)
            return failed("defect", FailureKind.AUTHENTICATION, "Missing MongoDB URI");
        String uri = credential.reveal();
        if (!(uri.startsWith("mongodb://") || uri.startsWith("mongodb+srv://"))
                || uri.getBytes(StandardCharsets.UTF_8).length > 4096
                || uri.indexOf(0) >= 0
                || uri.indexOf('\r') >= 0
                || uri.indexOf('\n') >= 0)
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid MongoDB URI");
        MongoClientSettings settings;
        try {
            settings =
                    MongoClientSettings.builder()
                            .applyConnectionString(new ConnectionString(uri))
                            .timeout(Math.max(1, client.timeout.toMillis()), TimeUnit.MILLISECONDS)
                            .build();
        } catch (IllegalArgumentException malformed) {
            return failed("defect", FailureKind.VALIDATION, "MongoDB connection URI was rejected");
        } catch (MongoException failed) {
            return classify(failed);
        }
        try (MongoClient driver = MongoClients.create(settings)) {
            MongoCollection<BsonDocument> collection =
                    driver.getDatabase(client.database)
                            .getCollection(selection.collection, BsonDocument.class);
            MongoIterable<BsonDocument> query =
                    selection.pipeline == null
                            ? collection.find(selection.filter).limit(client.maxDocuments + 1)
                            : collection.aggregate(selection.pipeline);
            try (MongoCursor<BsonDocument> cursor = query.iterator()) {
                List<ObjectNode> documents = new ArrayList<>();
                int size = 0;
                String quoted =
                        com.fasterxml.jackson.databind.node.TextNode.valueOf(uri).toString();
                String credentialText = quoted.substring(1, quoted.length() - 1);
                while (cursor.hasNext()) {
                    if (documents.size() >= client.maxDocuments) return truncated(documents);
                    String canonical = cursor.next().toJson(EXTENDED_JSON);
                    ObjectNode node = (ObjectNode) MongoDBClient.JSON.readTree(canonical);
                    String encoded = node.toString();
                    if (encoded.contains(credentialText))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "MongoDB response contained a credential");
                    int bytes = encoded.getBytes(StandardCharsets.UTF_8).length;
                    if (bytes > client.maxResponseBytes - size) return truncated(documents);
                    documents.add(node);
                    size += bytes;
                }
                return QueryAttempt.branch(
                        success, new DocumentSet(documents), Receipt.empty(), null);
            }
        } catch (MongoInterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new InterruptedException("MongoDB read interrupted");
        } catch (BSONException | IOException invalid) {
            return failed(
                    "invalidResponse", FailureKind.PROTOCOL, "Invalid MongoDB document response");
        } catch (MongoException error) {
            return classify(error);
        }
    }

    QueryAttempt<DocumentSet> classify(MongoException error) {
        if (error instanceof MongoSocketException
                || error instanceof MongoTimeoutException
                || error instanceof MongoExecutionTimeoutException
                || error.getCode() == 50
                || (error instanceof MongoCommandException
                        && "MaxTimeMSExpired"
                                .equals(((MongoCommandException) error).getErrorCodeName()))
                || error.hasErrorLabel("NetworkError")
                || error.hasErrorLabel("NetworkTimeoutError")
                || error.hasErrorLabel("ExceededTimeLimitError"))
            return retry(FailureKind.TRANSPORT);
        if (error.hasErrorLabel("RetryableReadError")) return retry(FailureKind.AVAILABILITY);
        if (error instanceof MongoCommandException || error instanceof MongoSecurityException)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "MongoDB rejected the document query");
        return retry(FailureKind.TRANSPORT);
    }

    private QueryAttempt<DocumentSet> truncated(List<ObjectNode> documents) {
        return QueryAttempt.branch(
                "truncated",
                new DocumentSet(documents),
                Receipt.empty(),
                new Failure(
                        FailureKind.RESPONSE_TOO_LARGE,
                        "mongodb",
                        operation,
                        "MongoDB result limit was reached"));
    }

    private QueryAttempt<DocumentSet> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new DocumentSet(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "mongodb", operation, message));
    }

    private QueryAttempt<DocumentSet> retry(FailureKind kind) {
        return QueryAttempt.retry(
                new Failure(kind, "mongodb", operation, "MongoDB read is temporarily unavailable"),
                Duration.ZERO);
    }
}
