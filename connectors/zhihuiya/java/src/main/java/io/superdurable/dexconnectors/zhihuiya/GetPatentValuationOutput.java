// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.annotation.*;

/** Valuation metrics for one patent. */
public final class GetPatentValuationOutput {
    /** Publication number identifying the patent. */
    public final String publicationNumber;

    /** Stable provider identifier for the patent. */
    public final String patentID;

    /** Estimated value in US dollars. */
    public final long patentValueUSD;

    /** Legal value score. */
    public final long legalScore;

    /** Market value score. */
    public final long marketScore;

    /** Economic value score. */
    public final long economyScore;

    /** Strategic value score. */
    public final long strategicScore;

    /** Technology value score. */
    public final long technologyScore;

    /** Restore the patent fields from Dex. */
    @JsonCreator
    public GetPatentValuationOutput(
            @JsonProperty("publicationNumber") String publicationNumber,
            @JsonProperty("patentID") String patentID,
            @JsonProperty("patentValueUSD") long patentValueUSD,
            @JsonProperty("legalScore") long legalScore,
            @JsonProperty("marketScore") long marketScore,
            @JsonProperty("economyScore") long economyScore,
            @JsonProperty("strategicScore") long strategicScore,
            @JsonProperty("technologyScore") long technologyScore) {
        this.publicationNumber = publicationNumber;
        this.patentID = patentID;
        this.patentValueUSD = patentValueUSD;
        this.legalScore = legalScore;
        this.marketScore = marketScore;
        this.economyScore = economyScore;
        this.strategicScore = strategicScore;
        this.technologyScore = technologyScore;
    }
}
