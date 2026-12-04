// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
import java.util.zip.GZIPInputStream;

final class ResultPartition {
    private static final int BODY_LIMIT = 256 << 20;
    final ObjectNode status = SnowflakeClient.JSON.createObjectNode();
    private final List<List<String>> rawRows = new ArrayList<>();
    private JsonNode metadata, stats;
    private boolean skipped;
    private long rawBytes;

    static ResultPartition read(ProviderHttpResponse response, int maxRows, int maxBytes)
            throws IOException {
        byte[] bytes = response.readBoundedBody(BODY_LIMIT);
        InputStream encoded = new ByteArrayInputStream(bytes);
        try (InputStream body =
                        "gzip".equalsIgnoreCase(response.getHeaders().first("Content-Encoding"))
                                ? new LimitedBody(new GZIPInputStream(encoded))
                                : encoded;
                JsonParser parser = SnowflakeClient.JSON.getFactory().createParser(body)) {
            ResultPartition partition = new ResultPartition();
            JsonToken first = parser.nextToken();
            if (first == JsonToken.START_ARRAY) partition.readRows(parser, maxRows, maxBytes);
            else if (first == JsonToken.START_OBJECT)
                partition.readFields(parser, maxRows, maxBytes);
            else throw invalid();
            if (parser.nextToken() != null) throw invalid();
            return partition;
        }
    }

    private void readFields(JsonParser parser, int maxRows, int maxBytes) throws IOException {
        ObjectReader trees =
                SnowflakeClient.JSON
                        .reader()
                        .without(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String field = parser.currentName();
            JsonToken token = parser.nextToken();
            if (token == JsonToken.VALUE_NULL) continue;
            switch (field) {
                case "data":
                    if (token != JsonToken.START_ARRAY) throw invalid();
                    readRows(parser, maxRows, maxBytes);
                    break;
                case "resultSetMetaData":
                case "stats":
                    if (token != JsonToken.START_OBJECT) throw invalid();
                    JsonNode tree = trees.readTree(parser);
                    if (field.equals("stats")) stats = tree;
                    else metadata = tree;
                    break;
                case "createdOn":
                    if (token != JsonToken.VALUE_NUMBER_INT) throw invalid();
                    status.put(field, parser.getLongValue());
                    break;
                case "code":
                case "sqlState":
                case "statementHandle":
                    if (token != JsonToken.VALUE_STRING) throw invalid();
                    status.put(field, parser.getText());
                    break;
                default:
                    parser.skipChildren();
            }
        }
        if (parser.currentToken() != JsonToken.END_OBJECT) throw invalid();
    }

    private void readRows(JsonParser parser, int maxRows, int maxBytes) throws IOException {
        while (parser.nextToken() != JsonToken.END_ARRAY) {
            JsonToken token = parser.currentToken();
            if (token == null) throw invalid();
            if (skipped || rawRows.size() >= maxRows) {
                skipped = true;
                parser.skipChildren();
                continue;
            }
            long rowBytes = 2;
            List<String> row = new ArrayList<>();
            if (token != JsonToken.VALUE_NULL) {
                if (token != JsonToken.START_ARRAY) throw invalid();
                while (parser.nextToken() != JsonToken.END_ARRAY) {
                    token = parser.currentToken();
                    if (token != JsonToken.VALUE_NULL && token != JsonToken.VALUE_STRING)
                        throw invalid();
                    String text = token == JsonToken.VALUE_NULL ? null : parser.getText();
                    rowBytes +=
                            text == null ? 5 : text.getBytes(StandardCharsets.UTF_8).length + 3L;
                    row.add(text);
                }
            }
            rawBytes += rowBytes;
            if (rawBytes > 2L * maxBytes) skipped = true;
            else rawRows.add(row);
        }
    }

    List<Column> columns() throws IOException {
        if (metadata == null) throw invalid();
        JsonNode format = metadata.path("format");
        if (!format.isNull()
                && !format.isMissingNode()
                && (!format.isTextual()
                        || !Arrays.asList("", "jsonv2").contains(format.textValue())))
            throw invalid();
        List<Column> result = new ArrayList<>();
        JsonNode rowType = metadata.path("rowType");
        if (!rowType.isMissingNode() && !rowType.isNull() && !rowType.isArray()) throw invalid();
        for (JsonNode column : rowType) {
            String name = column.path("name").textValue();
            String type = column.path("type").textValue();
            if (name == null || name.isEmpty() || type == null || type.isEmpty()) throw invalid();
            JsonNode nullable = column.path("nullable");
            if (!nullable.isMissingNode() && !nullable.isNull() && !nullable.isBoolean())
                throw invalid();
            result.add(
                    new Column(
                            name,
                            type.toLowerCase(Locale.ROOT),
                            number(column, "precision"),
                            number(column, "scale"),
                            number(column, "length"),
                            nullable.asBoolean(false)));
        }
        return result;
    }

    StatementResult convert(GetStatementResultInput input, List<Column> columns, int maxBytes)
            throws IOException {
        List<Map<String, Object>> rows = new ArrayList<>();
        long encodedBytes = 2;
        for (List<String> raw : rawRows) {
            if (raw.size() != columns.size()) throw invalid();
            Map<String, Object> row = new LinkedHashMap<>();
            for (int index = 0; index < columns.size(); index++) {
                Column column = columns.get(index);
                row.put(column.name, ResultValues.decode(column, raw.get(index)));
            }
            encodedBytes += SnowflakeClient.JSON.writeValueAsBytes(row).length + 1L;
            if (encodedBytes > maxBytes) {
                skipped = true;
                break;
            }
            rows.add(row);
        }
        int partitionCount = 0;
        Long total = null;
        if (input.partition == 0) {
            JsonNode partitions = metadata.path("partitionInfo");
            if (!partitions.isMissingNode() && !partitions.isNull() && !partitions.isArray())
                throw invalid();
            partitionCount = partitions.size();
            if (metadata.hasNonNull("numRows")) total = number(metadata, "numRows");
        }
        StatementStats counts =
                stats == null
                        ? null
                        : new StatementStats(
                                number(stats, "numRowsInserted"),
                                number(stats, "numRowsUpdated"),
                                number(stats, "numRowsDeleted"),
                                number(stats, "numDuplicateRowsUpdated"));
        return new StatementResult(
                input.statementHandle,
                columns,
                rows,
                input.partition,
                partitionCount,
                total,
                skipped,
                counts,
                submittedAt(status));
    }

    private static long number(JsonNode node, String field) throws IOException {
        JsonNode value = node.path(field);
        if (value.isMissingNode() || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw invalid();
        return value.longValue();
    }

    static String submittedAt(JsonNode status) {
        if (status == null) return null;
        JsonNode time = status.path("createdOn");
        return time.isIntegralNumber() && time.canConvertToLong() && time.longValue() > 0
                ? Rfc3339NanoTimestamp.fromInstant(Instant.ofEpochMilli(time.longValue())).toWire()
                : null;
    }

    private static IOException invalid() {
        return new IOException("Invalid Snowflake partition");
    }

    static final class Oversized extends IOException {}

    private static final class LimitedBody extends FilterInputStream {
        private long remaining = BODY_LIMIT;

        LimitedBody(InputStream input) {
            super(input);
        }

        @Override
        public int read() throws IOException {
            int value = super.read();
            if (value >= 0 && --remaining < 0) throw new Oversized();
            return value;
        }

        @Override
        public int read(byte[] bytes, int offset, int length) throws IOException {
            int count = super.read(bytes, offset, (int) Math.min(length, remaining + 1));
            if (count > 0 && (remaining -= count) < 0) throw new Oversized();
            return count;
        }
    }
}
