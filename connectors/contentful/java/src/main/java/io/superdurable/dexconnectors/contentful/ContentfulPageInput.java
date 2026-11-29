// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

/** Select a page in one Contentful environment. */
public final class ContentfulPageInput {
    /** Contentful space ID. */
    public final String spaceId;

    /** Contentful environment ID. */
    public final String environmentId;

    /** Maximum page size from 1 to 1000. Zero uses the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Nonnegative offset. Zero selects the first page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long skip;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ContentfulPageInput(
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("environmentId") String environmentId,
            @JsonProperty("limit") long limit,
            @JsonProperty("skip") long skip) {
        this.spaceId = spaceId;
        this.environmentId = environmentId;
        this.limit = limit;
        this.skip = skip;
    }
}
