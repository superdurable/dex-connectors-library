// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.annotation.*;

/** Metadata for one matching policy. */
public final class PolicyCard {
    /** Policy title. */
    public final String title;

    /** Publication date supplied by the provider. */
    public final String date;

    /** Source identifier. */
    public final String source;

    /** Original document link as supplied by the provider. */
    public final String originalURL;

    /** Construct the value used by Dex. */
    @JsonCreator
    public PolicyCard(
            @JsonProperty("title") String title,
            @JsonProperty("date") String date,
            @JsonProperty("source") String source,
            @JsonProperty("originalURL") String originalURL) {
        this.title = title;
        this.date = date;
        this.source = source;
        this.originalURL = originalURL;
    }
}
