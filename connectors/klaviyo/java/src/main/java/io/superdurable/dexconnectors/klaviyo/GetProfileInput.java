// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Read one profile using its opaque ID. */
public final class GetProfileInput {
    /** Klaviyo profile ID. */
    public final String id;

    /** Construct the GetProfileInput wire value. */
    @JsonCreator
    public GetProfileInput(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
