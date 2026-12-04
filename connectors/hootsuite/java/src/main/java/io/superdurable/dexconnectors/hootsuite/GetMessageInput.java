// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Identify an outbound Hootsuite message. */
public final class GetMessageInput {
    /** Decimal Hootsuite message ID. */
    public final String id;

    /** Construct the GetMessageInput value. */
    @JsonCreator
    public GetMessageInput(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
