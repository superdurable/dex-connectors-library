// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

/** Read a published entry. */
public final class GetEntryInput {
    /** Contentful space ID. */
    public final String spaceId;

    /** Contentful environment ID. */
    public final String environmentId;

    /** Published entry ID. */
    public final String entryId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetEntryInput(
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("environmentId") String environmentId,
            @JsonProperty("entryId") String entryId) {
        this.spaceId = spaceId;
        this.environmentId = environmentId;
        this.entryId = entryId;
    }
}
