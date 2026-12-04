// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

/** Read the space metadata. */
public final class GetSpaceInput {
    /** Contentful space ID. */
    public final String spaceId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetSpaceInput(@JsonProperty("spaceId") String spaceId) {
        this.spaceId = spaceId;
    }
}
