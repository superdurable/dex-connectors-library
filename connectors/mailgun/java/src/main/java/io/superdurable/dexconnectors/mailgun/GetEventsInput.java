// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** Select a sending domain and a bounded events page. */
public final class GetEventsInput {
    /** Sending domain name. */
    public final String domain;

    /** Page size up to 300. Zero uses Mailgun’s default. */
    public final long limit;

    /** Construct the GetEventsInput value. */
    @JsonCreator
    public GetEventsInput(
            @JsonProperty("domain") String domain, @JsonProperty("limit") long limit) {
        this.domain = domain == null ? "" : domain;
        this.limit = limit;
    }
}
