// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import org.bson.BsonDocument;

import java.nio.charset.StandardCharsets;
import java.util.*;

final class PreparedRead {
    private static final Set<String> READ_STAGES =
            new HashSet<>(
                    Arrays.asList(
                            "$match",
                            "$project",
                            "$group",
                            "$sort",
                            "$limit",
                            "$skip",
                            "$unwind",
                            "$addFields",
                            "$count",
                            "$lookup",
                            "$facet",
                            "$replaceRoot",
                            "$replaceWith"));
    final String collection;
    final BsonDocument filter;
    final List<BsonDocument> pipeline;

    private PreparedRead(String collection, BsonDocument filter, List<BsonDocument> pipeline) {
        if (collection == null || !collection.matches("[A-Za-z_][A-Za-z0-9_.-]*"))
            throw new IllegalArgumentException("Invalid collection");
        this.collection = collection;
        this.filter = filter;
        this.pipeline = pipeline;
    }

    static PreparedRead find(FindDocumentsInput input) {
        if (input == null) throw new IllegalArgumentException("Missing filter input");
        return new PreparedRead(
                input.collection,
                input.filter == null ? new BsonDocument() : decode(input.filter, false),
                null);
    }

    static PreparedRead aggregate(AggregateDocumentsInput input, int maxDocuments) {
        if (input == null || input.pipeline.isEmpty() || input.pipeline.size() > 20)
            throw new IllegalArgumentException("Invalid aggregation pipeline");
        List<BsonDocument> pipeline = new ArrayList<>();
        for (ObjectNode stage : input.pipeline) {
            if (stage == null
                    || stage.size() != 1
                    || !READ_STAGES.contains(stage.fieldNames().next()))
                throw new IllegalArgumentException("Unsupported aggregation stage");
            pipeline.add(decode(stage, true));
        }
        pipeline.add(new BsonDocument("$limit", new org.bson.BsonInt64(maxDocuments + 1L)));
        return new PreparedRead(input.collection, null, pipeline);
    }

    private static BsonDocument decode(ObjectNode value, boolean pipeline) {
        String json = ordered(value, pipeline).toString();
        long bytes = json.getBytes(StandardCharsets.UTF_8).length;
        for (int i = 0; i < json.length(); i++) {
            char c = json.charAt(i);
            if (c == '<' || c == '>' || c == '&') bytes += 5;
            if (c == 0x2028 || c == 0x2029) bytes += 3;
        }
        if (bytes > 65536)
            throw new IllegalArgumentException("MongoDB stage or filter exceeds 64 KiB");
        return BsonDocument.parse(json);
    }

    private static JsonNode ordered(JsonNode value, boolean pipeline) {
        if (value.isArray()) {
            ArrayNode array = MongoDBClient.JSON.createArrayNode();
            for (JsonNode child : value) array.add(ordered(child, pipeline));
            return array;
        }
        if (!value.isObject()) return value;
        List<String> keys = new ArrayList<>();
        value.fieldNames().forEachRemaining(keys::add);
        keys.sort(PreparedRead::compareKeys);
        ObjectNode result = MongoDBClient.JSON.createObjectNode();
        for (String key : keys) {
            if (key.equals("$where")
                    || key.equals("$function")
                    || key.equals("$accumulator")
                    || pipeline && (key.equals("$out") || key.equals("$merge")))
                throw new IllegalArgumentException("Prohibited MongoDB operator");
            result.set(key, ordered(value.get(key), pipeline));
        }
        return result;
    }

    private static int compareKeys(String a, String b) {
        int i = 0;
        while (i < a.length() && i < b.length()) {
            int x = a.codePointAt(i), y = b.codePointAt(i);
            if (x != y) return Integer.compare(x, y);
            i += Character.charCount(x);
        }
        return Integer.compare(a.length(), b.length());
    }
}
