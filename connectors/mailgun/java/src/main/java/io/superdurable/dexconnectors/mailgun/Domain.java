// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.annotation.*;

/** One sending domain. */
public final class Domain {
    /** DNS domain name. */
    public final String name;

    /** Provider verification state. */
    public final String state;

    /** Construct the Domain value. */
    @JsonCreator
    public Domain(@JsonProperty("name") String name, @JsonProperty("state") String state) {
        this.name = name == null ? "" : name;
        this.state = state == null ? "" : state;
    }
}
