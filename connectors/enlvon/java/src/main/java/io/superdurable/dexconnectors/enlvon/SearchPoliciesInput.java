// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.annotation.*;

/** Search electricity policy cards. */
public final class SearchPoliciesInput {
    /** Public search phrase. */
    public final String query;

    /** Return up to 50 cards. Zero requests the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long topK;

    /** Construct the value used by Dex. */
    @JsonCreator
    public SearchPoliciesInput(
            @JsonProperty("query") String query, @JsonProperty("topK") long topK) {
        this.query = query;
        this.topK = topK;
    }
}
