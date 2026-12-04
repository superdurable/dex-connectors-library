// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Submit a deduplicated event for a single profile. */
public final class CreateEventInput {
    /** Profile email. */
    public final String email;

    /** Name of the Klaviyo metric. */
    public final String metricName;

    /** Optional string event properties. */
    public final Map<String, String> properties;

    /** Construct the CreateEventInput wire value. */
    @JsonCreator
    public CreateEventInput(
            @JsonProperty("email") String email,
            @JsonProperty("metricName") String metricName,
            @JsonProperty("properties") Map<String, String> properties) {
        this.email = email == null ? "" : email;
        this.metricName = metricName == null ? "" : metricName;
        this.properties = properties;
    }
}
