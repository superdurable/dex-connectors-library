// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Meta performance metrics with decimal values stored as text. */
public final class InsightMetrics {
    /** Numeric Meta ad account ID. */
    public final String accountId;
    /** Campaign ID when reported. */
    public final String campaignId;
    /** Ad set ID when reported. */
    public final String adSetId;
    /** Ad ID when reported. */
    public final String adId;
    /** First reporting date in YYYY-MM-DD form. */
    public final String dateStart;
    /** Last reporting date in YYYY-MM-DD form. */
    public final String dateStop;
    /** Impression count as decimal text. */
    public final String impressions;
    /** Click count as decimal text. */
    public final String clicks;
    /** Spend as decimal text in the account currency. */
    public final String spend;

    /**
     * Construct this value from its Meta fields.
     *
     * @param accountId Numeric Meta ad account ID.
     * @param campaignId Campaign ID when reported.
     * @param adSetId Ad set ID when reported.
     * @param adId Ad ID when reported.
     * @param dateStart First reporting date in YYYY-MM-DD form.
     * @param dateStop Last reporting date in YYYY-MM-DD form.
     * @param impressions Impression count as decimal text.
     * @param clicks Click count as decimal text.
     * @param spend Spend as decimal text in the account currency.
     */
    @JsonCreator
    public InsightMetrics(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("campaignId") String campaignId,
            @JsonProperty("adSetId") String adSetId,
            @JsonProperty("adId") String adId,
            @JsonProperty("dateStart") String dateStart,
            @JsonProperty("dateStop") String dateStop,
            @JsonProperty("impressions") String impressions,
            @JsonProperty("clicks") String clicks,
            @JsonProperty("spend") String spend) {
        this.accountId = accountId == null ? "" : accountId;
        this.campaignId = campaignId == null ? "" : campaignId;
        this.adSetId = adSetId == null ? "" : adSetId;
        this.adId = adId == null ? "" : adId;
        this.dateStart = dateStart == null ? "" : dateStart;
        this.dateStop = dateStop == null ? "" : dateStop;
        this.impressions = impressions == null ? "" : impressions;
        this.clicks = clicks == null ? "" : clicks;
        this.spend = spend == null ? "" : spend;
    }
}
