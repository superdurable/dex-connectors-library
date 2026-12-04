// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.zip.GZIPInputStream;

final class SubmitStatementOperation
        extends StatementMutation<SubmitStatementInput, StatementSubmission> {
    private static final int MAX_RESPONSE_BYTES = 256 << 20;
    private static final MutationDefinition DEFINITION =
            SnowflakeClient.definition("submitStatement", MutationDefinition.class);

    SubmitStatementOperation(SnowflakeClient client) {
        super(client, "submitStatement", new StatementSubmission("", null));
    }

    public MutationDefinition definition() {
        return DEFINITION;
    }

    public MutationAttempt<StatementSubmission> invoke(Call call, SubmitStatementInput input)
            throws InterruptedException {
        ObjectNode bindings;
        try {
            bindings = StatementBindings.encode(input);
        } catch (IllegalArgumentException invalid) {
            return failed("defect", FailureKind.VALIDATION, invalid.getMessage(), Receipt.empty());
        }
        if (!HANDLE.matcher(call.getIdempotencyKey()).matches())
            return failed(
                    "defect",
                    FailureKind.LOCAL_DEFECT,
                    "the Step's idempotency key is not a UUID",
                    Receipt.empty());
        ObjectNode request = client.statementRequest().put("statement", input.statement);
        if (bindings.size() > 0) request.set("bindings", bindings);
        byte[] body;
        try {
            body = SnowflakeClient.JSON.writeValueAsBytes(request);
        } catch (IOException invalid) {
            return failed(
                    "defect",
                    FailureKind.LOCAL_DEFECT,
                    "the statement request body could not be encoded",
                    Receipt.empty());
        }
        return post(
                call,
                "/api/v2/statements?async=true&requestId="
                        + call.getIdempotencyKey()
                        + "&retry=true",
                body,
                null);
    }

    MutationAttempt<StatementSubmission> classify(
            Call call, ProviderHttpResponse response, String unused) {
        if (response.getStatusCode() != 200 && response.getStatusCode() != 202)
            return statusOutcome(call, response, null, null);
        try {
            byte[] bytes = response.readBoundedBody(MAX_RESPONSE_BYTES);
            InputStream encoded = new ByteArrayInputStream(bytes);
            try (InputStream body =
                            "gzip".equalsIgnoreCase(response.getHeaders().first("Content-Encoding"))
                                    ? new LimitedBody(new GZIPInputStream(encoded))
                                    : encoded;
                    JsonParser parser = SnowflakeClient.JSON.getFactory().createParser(body)) {
                if (parser.nextToken() != JsonToken.START_OBJECT) throw new IOException();
                String handle = "", code = "", state = "", createdAt = null;
                while (parser.nextToken() == JsonToken.FIELD_NAME) {
                    String field = parser.currentName();
                    JsonToken token = parser.nextToken();
                    if (token == JsonToken.VALUE_NULL) continue;
                    switch (field) {
                        case "statementHandle":
                            handle = text(parser);
                            break;
                        case "code":
                            code = text(parser);
                            break;
                        case "sqlState":
                            state = text(parser);
                            break;
                        case "createdOn":
                            if (token != JsonToken.VALUE_NUMBER_INT) throw new IOException();
                            long millis = parser.getLongValue();
                            createdAt =
                                    millis > 0
                                            ? Rfc3339NanoTimestamp.fromInstant(
                                                            Instant.ofEpochMilli(millis))
                                                    .toWire()
                                            : null;
                            break;
                        case "stats":
                        case "resultSetMetaData":
                            if (token != JsonToken.START_OBJECT) throw new IOException();
                            parser.skipChildren();
                            break;
                        case "data":
                            if (token != JsonToken.START_ARRAY) throw new IOException();
                            parser.skipChildren();
                            break;
                        default:
                            parser.skipChildren();
                    }
                }
                if (parser.currentToken() != JsonToken.END_OBJECT
                        || parser.nextToken() != null
                        || !HANDLE.matcher(handle).matches()) throw new IOException();
                return MutationAttempt.branch(
                        "submitted",
                        new StatementSubmission(handle, createdAt),
                        receipt(
                                call,
                                handle,
                                code.matches("[0-9]{6}") ? code : "",
                                state.matches("[0-9A-Z]{5}") ? state : ""));
            }
        } catch (IOException | BodyTooLargeException invalid) {
            return MutationAttempt.retry(
                    failure(
                            FailureKind.PROTOCOL,
                            "Snowflake accepted the request but its response held no readable"
                                + " statement handle"),
                    Duration.ZERO);
        }
    }

    private static String text(JsonParser parser) throws IOException {
        if (parser.currentToken() != JsonToken.VALUE_STRING) throw new IOException();
        return parser.getText();
    }

    private static final class LimitedBody extends FilterInputStream {
        private long remaining = MAX_RESPONSE_BYTES;

        LimitedBody(InputStream source) {
            super(source);
        }

        @Override
        public int read() throws IOException {
            int value = super.read();
            if (value >= 0 && --remaining < 0) throw new IOException("response exceeded limit");
            return value;
        }

        @Override
        public int read(byte[] buffer, int offset, int length) throws IOException {
            int read = super.read(buffer, offset, (int) Math.min(length, remaining + 1));
            if (read > 0 && (remaining -= read) < 0)
                throw new IOException("response exceeded limit");
            return read;
        }
    }
}
