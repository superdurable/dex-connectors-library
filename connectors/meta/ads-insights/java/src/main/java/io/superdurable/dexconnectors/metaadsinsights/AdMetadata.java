// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** An ad, ad set, or campaign identity and delivery status. */
public final class AdMetadata {
    /** Stable numeric Meta object ID. */
    public final String id;
    /** Name displayed in Ads Manager. */
    public final String name;
    /** Status configured for the object. */
    public final String status;
    /** Delivery status after parent and review effects. */
    public final String effectiveStatus;

    /**
     * Construct this value from its Meta fields.
     *
     * @param id Stable numeric Meta object ID.
     * @param name Name displayed in Ads Manager.
     * @param status Status configured for the object.
     * @param effectiveStatus Delivery status after parent and review effects.
     */
    @JsonCreator
    public AdMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("status") String status,
            @JsonProperty("effectiveStatus") String effectiveStatus) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.status = status == null ? "" : status;
        this.effectiveStatus = effectiveStatus == null ? "" : effectiveStatus;
    }
}
