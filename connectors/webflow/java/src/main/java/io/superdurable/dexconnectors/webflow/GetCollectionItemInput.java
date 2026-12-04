// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.*;

/** Request for getCollectionItem. */
public final class GetCollectionItemInput {
    /** 24-character hexadecimal CMS collection ID. */
    public final String collectionId;

    /** 24-character hexadecimal CMS item ID. */
    public final String itemId;

    /** Select the CMS resource and page for this request. */
    @JsonCreator
    public GetCollectionItemInput(
            @JsonProperty("collectionId") String collectionId,
            @JsonProperty("itemId") String itemId) {
        this.collectionId = collectionId;
        this.itemId = itemId;
    }
}
