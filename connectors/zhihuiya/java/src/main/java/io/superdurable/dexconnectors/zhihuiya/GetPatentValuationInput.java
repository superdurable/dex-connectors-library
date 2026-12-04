// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.annotation.*;

/** Patent to look up by publication number. */
public final class GetPatentValuationInput {
    /** Publication number identifying the patent. */
    public final String publicationNumber;

    /** Restore the patent fields from Dex. */
    @JsonCreator
    public GetPatentValuationInput(@JsonProperty("publicationNumber") String publicationNumber) {
        this.publicationNumber = publicationNumber;
    }
}
