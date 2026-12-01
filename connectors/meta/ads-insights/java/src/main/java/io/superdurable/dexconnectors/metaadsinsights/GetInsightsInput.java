// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select one page of performance metrics. */
public final class GetInsightsInput {
    /** Numeric object ID or an ad account ID with the act_ prefix. */
    public final String objectId;
    /** Date preset such as last_7d, or blank for the provider window. */
    public final String datePreset;
    /** Maximum row count from 1 to 500, or zero for the provider default. */
    public final long limit;
    /** Opaque cursor from the previous page, or blank to begin. */
    public final String after;

    /**
     * Construct this value from its Meta fields.
     *
     * @param objectId Numeric object ID or an ad account ID with the act_ prefix.
     * @param datePreset Date preset such as last_7d, or blank for the provider window.
     * @param limit Maximum row count from 1 to 500, or zero for the provider default.
     * @param after Opaque cursor from the previous page, or blank to begin.
     */
    @JsonCreator
    public GetInsightsInput(
            @JsonProperty("objectId") String objectId,
            @JsonProperty("datePreset") String datePreset,
            @JsonProperty("limit") long limit,
            @JsonProperty("after") String after) {
        this.objectId = objectId == null ? "" : objectId;
        this.datePreset = datePreset == null ? "" : datePreset;
        this.limit = limit;
        this.after = after == null ? "" : after;
    }
}
