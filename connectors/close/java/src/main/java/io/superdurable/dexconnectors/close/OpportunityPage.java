// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** OpportunityPage contains a bounded page of opportunities. */
public final class OpportunityPage {
    /** Opportunities contains the returned records. */
    public final List<Opportunity> opportunities;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the OpportunityPage value. */
    @JsonCreator
    public OpportunityPage(
            @JsonProperty("opportunities") List<Opportunity> opportunities,
            @JsonProperty("hasMore") boolean hasMore) {
        this.opportunities =
                opportunities == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(opportunities));
        this.hasMore = hasMore;
    }
}
