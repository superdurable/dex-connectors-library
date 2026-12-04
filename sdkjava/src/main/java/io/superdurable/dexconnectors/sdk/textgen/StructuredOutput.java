// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.DeserializationContext;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonDeserializer;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;

/** Structured object requested from the provider. */
public final class StructuredOutput {
    /** Provider schema identifier. */
    public final String name;

    /** Optional instructions for the expected object. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** Original application schema used to validate the response. */
    public final ObjectNode schema;

    /**
     * Construct the structured output specification.
     *
     * @param name Provider schema identifier.
     * @param description Optional instructions for the expected object.
     * @param schema Original application schema used to validate the response.
     */
    @JsonCreator
    public StructuredOutput(
            @JsonProperty("name") String name,
            @JsonProperty("description") String description,
            @JsonProperty("schema") @JsonDeserialize(using = SchemaReader.class)
                    ObjectNode schema) {
        this.name = name == null ? "" : name;
        this.description = description == null ? "" : description;
        this.schema = schema;
    }

    /** Validate the schema identifier and portable JSON Schema subset before provider dispatch. */
    public void validate() {
        if (!name.matches("[A-Za-z0-9_-]{1,64}"))
            throw new IllegalArgumentException("invalid structured output name");
        PortableSchema.validate(schema);
    }

    static final class SchemaReader extends JsonDeserializer<ObjectNode> {
        @Override
        public ObjectNode deserialize(JsonParser parser, DeserializationContext context)
                throws IOException {
            return PortableSchema.JSON
                    .readerFor(ObjectNode.class)
                    .with(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .readValue(parser);
        }
    }
}
