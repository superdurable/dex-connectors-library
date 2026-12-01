// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

/** Confirm that a message was deleted or already absent. */
public final class DeletedMessage {
    /** Removed Hootsuite message ID. */
    public final String id;

    /** Construct the DeletedMessage value. */
    @JsonCreator
    public DeletedMessage(@JsonProperty("id") String id) {
        this.id = id == null ? "" : id;
    }
}
