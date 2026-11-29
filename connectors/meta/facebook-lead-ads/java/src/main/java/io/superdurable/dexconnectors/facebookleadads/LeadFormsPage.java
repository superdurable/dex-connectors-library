// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** LeadFormsPage contains one bounded page of lead forms. */
public final class LeadFormsPage {
    /** Forms are the form identities in provider order. */
    @JsonProperty("forms")
    public final List<LeadFormMetadata> forms;

    /** NextCursor is blank when Meta reported no later page. */
    @JsonProperty("nextCursor")
    public final String nextCursor;

    /** Construct LeadFormsPage from its wire fields. */
    @JsonCreator
    public LeadFormsPage(
            @JsonProperty("forms") List<LeadFormMetadata> forms,
            @JsonProperty("nextCursor") String nextCursor) {
        this.forms = forms == null ? Collections.emptyList() : forms;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
