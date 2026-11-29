// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

/** LeadFormMetadata contains a form's public identity and status. */
public final class LeadFormMetadata {
    /** ID is the stable Meta lead-form ID. */
    @JsonProperty("id")
    public final String id;

    /** Name is the untrusted display name. */
    @JsonProperty("name")
    public final String name;

    /** Status is Meta's form status. */
    @JsonProperty("status")
    public final String status;

    /** Construct LeadFormMetadata from its wire fields. */
    @JsonCreator
    public LeadFormMetadata(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("status") String status) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.status = status == null ? "" : status;
    }
}
