// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationContext;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonDeserializer;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectReader;
import java.io.IOException;
import java.util.List;
import java.util.Map;

final class ExactJson {
    private ExactJson() {}

    static final class Parameters extends JsonDeserializer<List<JsonNode>> {
        private static final ObjectReader READER = PostgreSqlValues.JSON.readerFor(new TypeReference<List<JsonNode>>() {})
                .without(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

        @Override public List<JsonNode> deserialize(JsonParser parser, DeserializationContext context) throws IOException {
            return READER.readValue(parser);
        }
    }

    static final class Rows extends JsonDeserializer<List<Map<String, JsonNode>>> {
        private static final ObjectReader READER = PostgreSqlValues.JSON.readerFor(
                new TypeReference<List<Map<String, JsonNode>>>() {}).without(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

        @Override public List<Map<String, JsonNode>> deserialize(JsonParser parser, DeserializationContext context)
                throws IOException {
            return READER.readValue(parser);
        }
    }
}
