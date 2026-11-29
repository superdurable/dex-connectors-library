// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

/** Read a published asset. */
public final class GetAssetInput {
    /** Contentful space ID. */
    public final String spaceId;

    /** Contentful environment ID. */
    public final String environmentId;

    /** Published asset ID. */
    public final String assetId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetAssetInput(
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("environmentId") String environmentId,
            @JsonProperty("assetId") String assetId) {
        this.spaceId = spaceId;
        this.environmentId = environmentId;
        this.assetId = assetId;
    }
}
