// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** Contact identifies a person and the lead that owns them. */
public final class Contact {
    /** ID is Close's contact identifier. */
    public final String id;

    /** Name is the contact's name or display name. */
    public final String name;

    /** LeadID is the parent lead identifier. */
    public final String leadId;

    /** Construct the Contact value. */
    @JsonCreator
    public Contact(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("leadId") String leadId) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.leadId = leadId == null ? "" : leadId;
    }
}
