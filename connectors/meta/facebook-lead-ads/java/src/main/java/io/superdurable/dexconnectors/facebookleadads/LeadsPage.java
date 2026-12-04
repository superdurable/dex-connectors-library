// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** LeadsPage contains one ordered page of lead identities without form answers. */
public final class LeadsPage {
    /** Leads are the lead identities returned by Meta. */
    @JsonProperty("leads")
    public final List<LeadMetadata> leads;

    /** NextCursor is blank when there is no later page. */
    @JsonProperty("nextCursor")
    public final String nextCursor;

    /** Construct LeadsPage from its wire fields. */
    @JsonCreator
    public LeadsPage(
            @JsonProperty("leads") List<LeadMetadata> leads,
            @JsonProperty("nextCursor") String nextCursor) {
        this.leads = leads == null ? Collections.emptyList() : leads;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
