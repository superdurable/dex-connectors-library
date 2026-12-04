// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

/** Read one document identity. */
public final class GetDocInput {
    /** Document identifier. */
    public final String docId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetDocInput(@JsonProperty("docId") String docId) {
        this.docId = docId;
    }
}
