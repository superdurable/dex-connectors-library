// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.function.Function;

final class RecordReplacement<I, O> extends RecordWrite<I, O> {
    private final Function<I, ReplacementFields> fields;
    private final Function<JsonNode, O> decode;

    RecordReplacement(
            CloseClient client,
            String operation,
            String collection,
            String prefix,
            String validationMessage,
            Function<I, String> identifier,
            Function<I, ReplacementFields> fields,
            Function<JsonNode, O> decode,
            O empty) {
        super(
                client,
                operation,
                collection,
                prefix,
                validationMessage,
                identifier,
                "PUT",
                "updated",
                empty);
        this.fields = fields;
        this.decode = decode;
    }

    @Override
    byte[] requestBody(I input) {
        return fields.apply(input).encode();
    }

    @Override
    O result(String id, byte[] body) throws IOException {
        return decode.apply(CloseClient.JSON.readTree(new String(body, StandardCharsets.UTF_8)));
    }
}
