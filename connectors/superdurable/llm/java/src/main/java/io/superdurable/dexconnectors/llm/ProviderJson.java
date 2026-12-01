// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.*;

import java.io.IOException;

final class ProviderJson {
    private ProviderJson() {}

    private static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);

    static JsonNode parse(byte[] body) throws IOException {
        JsonNode node;
        try {
            node = JSON.readTree(body);
        } catch (IOException e) {
            throw invalid();
        }
        if (node == null || node.isMissingNode()) throw invalid();
        return object(node);
    }

    static final class InvalidPayload extends IOException {
        private static final long serialVersionUID = 1L;

        InvalidPayload() {
            super("Invalid provider response payload");
        }
    }

    static InvalidPayload invalid() {
        return new InvalidPayload();
    }

    static boolean absent(JsonNode value) {
        return value.isNull() || value.isMissingNode();
    }

    static JsonNode object(JsonNode value) throws IOException {
        if (!absent(value) && !value.isObject()) throw invalid();
        return value;
    }

    static JsonNode array(JsonNode value) throws IOException {
        if (!absent(value) && !value.isArray()) throw invalid();
        return value;
    }

    static String string(JsonNode value) throws IOException {
        if (absent(value)) return "";
        if (!value.isTextual()) throw invalid();
        return value.textValue();
    }

    static long count(JsonNode value) throws IOException {
        if (absent(value)) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong()) throw invalid();
        return value.longValue();
    }
}
