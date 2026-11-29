// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.*;

import java.io.IOException;

/** Decode the Contentful JSON response with decimal precision when Dex restores a stored result. */
public final class ContentfulDocumentReader extends JsonDeserializer<JsonNode> {
    private static final ObjectReader DOCUMENT =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .readerFor(JsonNode.class);

    /** Decode the JSON subtree from the current position of the Dex value parser. */
    @Override
    public JsonNode deserialize(JsonParser parser, DeserializationContext context)
            throws IOException {
        return DOCUMENT.readValue(parser);
    }
}
