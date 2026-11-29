// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

/** The provider document returned by getCollectionItem. */
public final class GetCollectionItemOutput {
    /** Complete Webflow response, or null for a terminal failure. */
    public final JsonNode data;

    /** Restore the provider document, preserving arbitrary-precision numbers. */
    @JsonCreator
    public GetCollectionItemOutput(
            @JsonProperty("data") @JsonDeserialize(using = CmsDocumentReader.class) JsonNode data) {
        this.data = data;
    }
}
