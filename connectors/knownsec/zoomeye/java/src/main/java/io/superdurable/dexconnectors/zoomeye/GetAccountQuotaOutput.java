// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zoomeye;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Account quota returned by ZoomEye. */
public final class GetAccountQuotaOutput {
    /** Subscription plan name. */
    public final String plan;

    /** Available ordinary points as a decimal string. */
    public final String generalPoints;

    /** Available entitlement points as a decimal string. */
    public final String zoomeyePoints;

    /** Restore the subscription and point balances from a Dex result. */
    @JsonCreator
    public GetAccountQuotaOutput(
            @JsonProperty("plan") String plan,
            @JsonProperty("generalPoints") String generalPoints,
            @JsonProperty("zoomeyePoints") String zoomeyePoints) {
        this.plan = plan;
        this.generalPoints = generalPoints;
        this.zoomeyePoints = zoomeyePoints;
    }
}
