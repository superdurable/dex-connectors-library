// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

/** Read a published content type. */
public final class GetContentTypeInput {
    /** Contentful space ID. */
    public final String spaceId;

    /** Contentful environment ID. */
    public final String environmentId;

    /** Content type ID. */
    public final String contentTypeId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetContentTypeInput(
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("environmentId") String environmentId,
            @JsonProperty("contentTypeId") String contentTypeId) {
        this.spaceId = spaceId;
        this.environmentId = environmentId;
        this.contentTypeId = contentTypeId;
    }
}
