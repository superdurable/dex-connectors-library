// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EmbedInput asks Cohere to embed up to 96 texts as float vectors. */
public final class EmbedInput {
    /** Model is a Cohere Embed model ID. */
    @JsonProperty("model")
    public final String model;

    /** Texts are text inputs; the response has one vector per text. */
    @JsonProperty("texts")
    public final List<String> texts;

    /** InputType is search_document, search_query, classification, or clustering. */
    @JsonProperty("input_type")
    public final String inputType;

    /** Construct EmbedInput from its wire fields. */
    @JsonCreator
    public EmbedInput(
            @JsonProperty("model") String model,
            @JsonProperty("texts") List<String> texts,
            @JsonProperty("input_type") String inputType) {
        this.model = model == null ? "" : model;
        this.texts = texts == null ? Collections.emptyList() : texts;
        this.inputType = inputType == null ? "" : inputType;
    }
}
