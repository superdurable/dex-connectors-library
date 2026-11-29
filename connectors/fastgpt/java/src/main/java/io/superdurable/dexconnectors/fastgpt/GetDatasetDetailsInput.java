// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fastgpt;

import com.fasterxml.jackson.annotation.*;

/** Input to the getDatasetDetails query. */
public final class GetDatasetDetailsInput {
    /** Knowledge base ID copied from its FastGPT URL. */
    public final String id;

    /** Construct the GetDatasetDetailsInput wire value. */
    @JsonCreator
    public GetDatasetDetailsInput(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
