// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateContactInput replaces selected contact fields. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateContactInput {

    /** ContactID identifies the contact to change. */
    public final String contactId;

    /** Name replaces the contact name when present. */
    public final String name;

    /** Title replaces the contact title when present; empty clears it. */
    public final String title;

    /** Construct the UpdateContactInput value. */
    @JsonCreator
    public UpdateContactInput(
            @JsonProperty("contactId") String contactId,
            @JsonProperty("name") String name,
            @JsonProperty("title") String title) {
        this.contactId = contactId == null ? "" : contactId;
        this.name = name;
        this.title = title;
    }
}
