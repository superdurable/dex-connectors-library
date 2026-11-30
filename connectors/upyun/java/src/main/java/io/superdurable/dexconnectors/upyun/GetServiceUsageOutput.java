// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import com.fasterxml.jackson.annotation.*;

/** Provider result for the storage usage. */
public final class GetServiceUsageOutput {
    /** Nonnegative number of stored bytes. */
    public final long bytes;

    /** Bind usage reported by the configured bucket. */
    @JsonCreator
    public GetServiceUsageOutput(@JsonProperty("bytes") long bytes) {
        this.bytes = bytes;
    }
}
