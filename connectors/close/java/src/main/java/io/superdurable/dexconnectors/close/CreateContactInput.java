// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateContactInput supplies a name and existing parent lead for a new contact. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateContactInput {
    /** LeadID identifies the existing parent lead. */
    public final String leadId;

    /** Name is the contact's nonempty display name. */
    public final String name;

    /** Title is an optional job title. */
    public final String title;

    /** Construct the CreateContactInput value. */
    @JsonCreator
    public CreateContactInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("name") String name,
            @JsonProperty("title") String title) {
        this.leadId = leadId == null ? "" : leadId;
        this.name = name == null ? "" : name;
        this.title = title;
    }
}
