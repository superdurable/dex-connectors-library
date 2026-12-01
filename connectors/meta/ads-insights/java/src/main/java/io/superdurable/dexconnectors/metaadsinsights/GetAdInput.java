// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select one ad by ID. */
public final class GetAdInput {
    /** Numeric ad ID from Ads Manager. */
    public final String adId;

    /**
     * Construct this value from its Meta fields.
     *
     * @param adId Numeric ad ID from Ads Manager.
     */
    @JsonCreator
    public GetAdInput(
            @JsonProperty("adId") String adId) {
        this.adId = adId == null ? "" : adId;
    }
}
