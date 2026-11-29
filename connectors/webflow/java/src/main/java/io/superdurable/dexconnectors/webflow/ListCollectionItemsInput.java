// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.*;

/** Request for listCollectionItems. */
public final class ListCollectionItemsInput {
    /** 24-character hexadecimal CMS collection ID. */
    public final String collectionId;

    /** Page size up to 100. Zero uses the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Zero-based page offset. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long offset;

    /** Select the CMS resource and page for this request. */
    @JsonCreator
    public ListCollectionItemsInput(
            @JsonProperty("collectionId") String collectionId,
            @JsonProperty("limit") long limit,
            @JsonProperty("offset") long offset) {
        this.collectionId = collectionId;
        this.limit = limit;
        this.offset = offset;
    }
}
