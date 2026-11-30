// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateLeadInput supplies the fields for a new Close lead. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateLeadInput {
    /** Name is the lead's nonempty display name. */
    public final String name;

    /** Description is optional free text. */
    public final String description;

    /** Construct the CreateLeadInput value. */
    @JsonCreator
    public CreateLeadInput(
            @JsonProperty("name") String name, @JsonProperty("description") String description) {
        this.name = name == null ? "" : name;
        this.description = description;
    }
}
