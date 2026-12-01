// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.annotation.*;

/** Routing acknowledgement returned by the Management API. */
public final class PublishedMessage {
    /** True if at least one queue accepted the publish. */
    public final boolean routed;

    /** Construct the PublishedMessage value. */
    @JsonCreator
    public PublishedMessage(@JsonProperty("routed") boolean routed) {
        this.routed = routed;
    }
}
