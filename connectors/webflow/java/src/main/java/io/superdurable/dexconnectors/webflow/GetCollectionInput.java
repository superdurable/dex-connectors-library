// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.*;

/** Request for getCollection. */
public final class GetCollectionInput {
    /** 24-character hexadecimal CMS collection ID. */
    public final String collectionId;

    /** Select the CMS resource and page for this request. */
    @JsonCreator
    public GetCollectionInput(@JsonProperty("collectionId") String collectionId) {
        this.collectionId = collectionId;
    }
}
