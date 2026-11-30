// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EmailPage contains a bounded page of email activities. */
public final class EmailPage {
    /** Emails contains the returned activities. */
    public final List<EmailActivity> emails;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the EmailPage value. */
    @JsonCreator
    public EmailPage(
            @JsonProperty("emails") List<EmailActivity> emails,
            @JsonProperty("hasMore") boolean hasMore) {
        this.emails =
                emails == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(emails));
        this.hasMore = hasMore;
    }
}
