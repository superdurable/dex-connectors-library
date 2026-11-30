// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** LeadPage contains one page and a continuation flag. */
public final class LeadPage {
    /** Leads contains the returned Close lead records. */
    public final List<Lead> leads;

    /** HasMore reports whether another lead page exists. */
    public final boolean hasMore;

    /** Construct the LeadPage value. */
    @JsonCreator
    public LeadPage(
            @JsonProperty("leads") List<Lead> leads, @JsonProperty("hasMore") boolean hasMore) {
        this.leads =
                leads == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(leads));
        this.hasMore = hasMore;
    }
}
