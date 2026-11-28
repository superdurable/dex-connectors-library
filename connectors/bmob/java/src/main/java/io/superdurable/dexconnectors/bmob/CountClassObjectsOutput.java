// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bmob;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Aggregate counters returned by Bmob. */
public final class CountClassObjectsOutput {
    /** Number of objects in the requested class. */
    public final long count;

    /** Restore the aggregate result from Dex. */
    @JsonCreator
    public CountClassObjectsOutput(@JsonProperty("count") long count) {
        this.count = count;
    }
}
