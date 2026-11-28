// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Daily quota for one enabled API. */
public final class Quota {
    /** Provider API category identifier. */
    public final String apiId;

    /** Provider API category name. */
    public final String apiName;

    /** Allocated requests for the current natural day. */
    public final long totalQuota;

    /** Consumed requests for the current natural day. */
    public final long totalUsed;

    /** Remaining requests for the current natural day. */
    public final long remainingQuota;

    /** Restore an API quota from its Dex representation. */
    @JsonCreator
    public Quota(
            @JsonProperty("apiId") String apiId,
            @JsonProperty("apiName") String apiName,
            @JsonProperty("totalQuota") long totalQuota,
            @JsonProperty("totalUsed") long totalUsed,
            @JsonProperty("remainingQuota") long remainingQuota) {
        this.apiId = apiId;
        this.apiName = apiName;
        this.totalQuota = totalQuota;
        this.totalUsed = totalUsed;
        this.remainingQuota = remainingQuota;
    }
}
