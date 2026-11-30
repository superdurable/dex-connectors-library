// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Up to 500 OKKI field definitions in provider order. */
public final class CustomerFields {
    /** Definitions with nonempty IDs, including custom fields. */
    public final List<CustomerField> fields;

    /** Retain the provider order in an immutable list. */
    @JsonCreator
    public CustomerFields(@JsonProperty("fields") List<CustomerField> fields) {
        this.fields = Collections.unmodifiableList(new ArrayList<>(fields));
    }
}
