// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Asynchronous event acceptance returned by Klaviyo. */
public final class EventAcceptance {
    /** True after HTTP 202. */
    public final boolean accepted;

    /** Construct the EventAcceptance wire value. */
    @JsonCreator
    public EventAcceptance(@JsonProperty("accepted") boolean accepted) {
        this.accepted = accepted;
    }
}
