// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select one cursor page in an ad account collection. */
public final class ListMarketingObjectsInput {
    /** Numeric ad account ID without the act_ prefix. */
    public final String accountId;
    /** Maximum object count from 1 to 500, or zero for the provider default. */
    public final long limit;
    /** Opaque cursor from the previous page, or blank to begin. */
    public final String after;

    /**
     * Construct this value from its Meta fields.
     *
     * @param accountId Numeric ad account ID without the act_ prefix.
     * @param limit Maximum object count from 1 to 500, or zero for the provider default.
     * @param after Opaque cursor from the previous page, or blank to begin.
     */
    @JsonCreator
    public ListMarketingObjectsInput(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("limit") long limit,
            @JsonProperty("after") String after) {
        this.accountId = accountId == null ? "" : accountId;
        this.limit = limit;
        this.after = after == null ? "" : after;
    }
}
