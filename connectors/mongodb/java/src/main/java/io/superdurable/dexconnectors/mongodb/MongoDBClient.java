// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.io.*;
import java.time.Duration;
import java.util.*;

/** Bind bounded native database reads. The connection URI is resolved for every Step attempt. */
public final class MongoDBClient {
    static final ObjectMapper JSON = new ObjectMapper();
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    final CredentialProvider<SecretString> credentials;
    final String database;
    final Duration timeout;
    final int maxDocuments;
    final int maxResponseBytes;

    /** Bind a database with a 15-second timeout, 100-document limit and 1 MiB output bound. */
    public MongoDBClient(String database, CredentialProvider<SecretString> credentials) {
        this(database, credentials, Duration.ofSeconds(15), 100, 1 << 20);
    }

    /** Bind a database with positive bounds of at most 1000 documents and 16 MiB. */
    public MongoDBClient(
            String database,
            CredentialProvider<SecretString> credentials,
            Duration timeout,
            int maxDocuments,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        if (database == null
                || !database.matches("[A-Za-z_][A-Za-z0-9_-]*")
                || timeout == null
                || timeout.isNegative()
                || timeout.isZero()
                || maxDocuments < 1
                || maxDocuments > 1000
                || maxResponseBytes < 1
                || maxResponseBytes > (16 << 20))
            throw new IllegalArgumentException("Invalid MongoDB read settings");
        this.database = database;
        this.timeout = timeout;
        this.maxDocuments = maxDocuments;
        this.maxResponseBytes = maxResponseBytes;
    }

    /** Bind the saved database settings and rotating URI from a named Dex project connection. */
    public static MongoDBClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "mongodb".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("MongoDB connection is missing"));
        if (!"mongodb".equals(selected.getProvider()))
            throw new IllegalArgumentException("MongoDB connection provider differs");
        String database = "";
        int maxDocs = 100;
        int byteLimit = 1 << 20;
        Duration timeout = Duration.ofSeconds(15);
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "database":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid MongoDB database setting");
                    database = value.textValue();
                    break;
                case "timeout":
                    long nanos = bound(value);
                    if (nanos != 0) timeout = Duration.ofNanos(nanos);
                    break;
                case "maxDocuments":
                    int count = Math.toIntExact(bound(value));
                    if (count != 0) maxDocs = count;
                    break;
                case "maxResponseBytes":
                    int bytes = Math.toIntExact(bound(value));
                    if (bytes != 0) byteLimit = bytes;
                    break;
                default:
                    throw new IllegalArgumentException("Unknown MongoDB setting");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("mongodb", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("connection_uri").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("connection_uri").textValue());
                        },
                        null);
        return new MongoDBClient(database, provider, timeout, maxDocs, byteLimit);
    }

    private static long bound(JsonNode value) {
        if (value.isTextual() && value.textValue().isEmpty()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid MongoDB numeric setting");
        return value.longValue();
    }

    /** Read documents matching the supplied Extended JSON filter. */
    public Query<FindDocumentsInput, DocumentSet> findDocuments() {
        return new DocumentRead<FindDocumentsInput>(this, "findDocuments", "found") {
            @Override
            PreparedRead prepare(FindDocumentsInput input) {
                return PreparedRead.find(input);
            }
        };
    }

    /** Run a bounded read-only aggregation pipeline. */
    public Query<AggregateDocumentsInput, DocumentSet> aggregateDocuments() {
        return new DocumentRead<AggregateDocumentsInput>(this, "aggregateDocuments", "aggregated") {
            @Override
            PreparedRead prepare(AggregateDocumentsInput input) {
                return PreparedRead.aggregate(input, maxDocuments);
            }
        };
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid MongoDB operation definition", error);
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                MongoDBClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/mongodb/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid MongoDB resource", e);
        }
    }
}
