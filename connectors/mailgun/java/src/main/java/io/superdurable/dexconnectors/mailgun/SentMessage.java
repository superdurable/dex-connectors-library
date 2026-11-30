// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** A confirmed queued message. */
public final class SentMessage {
    /** Mailgun message ID including angle brackets. */
    public final String id;

    /** Construct the SentMessage value. */
    @JsonCreator
    public SentMessage(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
