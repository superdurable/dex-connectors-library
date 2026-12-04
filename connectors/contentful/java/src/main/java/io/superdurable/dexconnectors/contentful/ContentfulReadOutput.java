// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

/** Complete published Contentful response. */
public final class ContentfulReadOutput {
    /** Provider JSON, absent on failure. */
    public final JsonNode data;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ContentfulReadOutput(
            @JsonProperty("data") @JsonDeserialize(using = ContentfulDocumentReader.class)
                    JsonNode data) {
        this.data = data;
    }
}
