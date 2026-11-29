// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

/** Complete Coda row response. */
public final class ListRowsOutput {
    /** Complete provider JSON. Null on a failure branch. */
    public final JsonNode data;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ListRowsOutput(
            @JsonProperty("data") @JsonDeserialize(using = CodaDocumentReader.class)
                    JsonNode data) {
        this.data = data;
    }
}
