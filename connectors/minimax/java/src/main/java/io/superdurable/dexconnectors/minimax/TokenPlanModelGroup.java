// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.minimax;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Usage windows for one MiniMax Token Plan model group. */
@com.fasterxml.jackson.annotation.JsonInclude(
        com.fasterxml.jackson.annotation.JsonInclude.Include.NON_NULL)
public final class TokenPlanModelGroup {
    /** Model group label. */
    public final String modelName;

    /** Reported five-hour remaining percentage, when supplied. */
    public final Double intervalRemainingPercent;

    /** Reported weekly remaining percentage, when supplied. */
    public final Double weeklyRemainingPercent;

    /** Five-hour reset time in Unix milliseconds. */
    public final long intervalResetAtMillis;

    /** Weekly reset time in Unix milliseconds. */
    public final long weeklyResetAtMillis;

    /** Raw interval status, when supplied. */
    public final Long intervalStatus;

    /** Raw weekly status, when supplied. */
    public final Long weeklyStatus;

    /** Restore a model group from its Dex representation. */
    @JsonCreator
    public TokenPlanModelGroup(
            @JsonProperty("modelName") String modelName,
            @JsonProperty("intervalRemainingPercent") Double intervalRemainingPercent,
            @JsonProperty("weeklyRemainingPercent") Double weeklyRemainingPercent,
            @JsonProperty("intervalResetAtMillis") long intervalResetAtMillis,
            @JsonProperty("weeklyResetAtMillis") long weeklyResetAtMillis,
            @JsonProperty("intervalStatus") Long intervalStatus,
            @JsonProperty("weeklyStatus") Long weeklyStatus) {
        this.modelName = modelName;
        this.intervalRemainingPercent = intervalRemainingPercent;
        this.weeklyRemainingPercent = weeklyRemainingPercent;
        this.intervalResetAtMillis = intervalResetAtMillis;
        this.weeklyResetAtMillis = weeklyResetAtMillis;
        this.intervalStatus = intervalStatus;
        this.weeklyStatus = weeklyStatus;
    }
}
