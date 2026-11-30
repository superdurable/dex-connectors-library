// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

import com.fasterxml.jackson.annotation.*;

/** Application metadata returned by Gowu. */
public final class AccessClientResult {
    /** Application description, or an empty string when absent. */
    public final String remark;

    /** Cumulative provider-reported API call count. */
    public final long apiCallCount;

    /** Restore the application description and cumulative call count. */
    @JsonCreator
    public AccessClientResult(
            @JsonProperty("remark") String remark,
            @JsonProperty("apiCallCount") long apiCallCount) {
        this.remark = java.util.Objects.requireNonNull(remark);
        this.apiCallCount = apiCallCount;
    }
}
