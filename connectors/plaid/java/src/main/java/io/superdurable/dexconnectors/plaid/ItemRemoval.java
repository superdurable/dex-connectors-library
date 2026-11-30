// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Confirmed disconnection of a Plaid Item. */
public final class ItemRemoval {
    /** True when the Item was removed or already absent. */
    public final boolean removed;

    /**
     * Restore the declared fields from a Dex payload.
     *
     * @param removed True when the Item was removed or already absent.
     */
    @JsonCreator
    public ItemRemoval(@JsonProperty("removed") boolean removed) {
        this.removed = removed;
    }
}
