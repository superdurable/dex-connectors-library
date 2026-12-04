// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import com.fasterxml.jackson.annotation.*;

/** Provider result for the daily push quota. */
public final class GetPushQuotaOutput {
    /** Daily message allowance. */
    public final long totalCount;

    /** Messages already sent today. */
    public final long pushCount;

    /** Remaining daily allowance. */
    public final long remainCount;

    /** Construct the result used by Dex. */
    @JsonCreator
    public GetPushQuotaOutput(
            @JsonProperty("totalCount") long totalCount,
            @JsonProperty("pushCount") long pushCount,
            @JsonProperty("remainCount") long remainCount) {
        this.totalCount = totalCount;
        this.pushCount = pushCount;
        this.remainCount = remainCount;
    }
}
