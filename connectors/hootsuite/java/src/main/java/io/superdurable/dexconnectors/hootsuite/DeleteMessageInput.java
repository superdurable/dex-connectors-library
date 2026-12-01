// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Identify one outbound message to delete. */
public final class DeleteMessageInput {
    /** Decimal message ID returned by scheduling or listing. */
    public final String id;

    /** Construct the DeleteMessageInput value. */
    @JsonCreator
    public DeleteMessageInput(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
