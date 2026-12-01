// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationContext;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonDeserializer;
import com.fasterxml.jackson.databind.ObjectReader;

import java.io.IOException;
import java.util.Map;

final class ExactResultRow extends JsonDeserializer<Map<String, Object>> {
    private static final ObjectReader READER =
            SnowflakeClient.JSON
                    .readerFor(new TypeReference<Map<String, Object>>() {})
                    .without(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .with(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);

    @Override
    public Map<String, Object> deserialize(JsonParser parser, DeserializationContext context)
            throws IOException {
        return READER.readValue(parser);
    }
}
