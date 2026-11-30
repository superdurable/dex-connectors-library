// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.annotation.*;

/** Public metadata for one OKKI company field. */
public final class CustomerField {
    /** Tenant field ID, retaining the provider's numeric spelling when supplied as a number. */
    public final String id;

    /** Field label in the source tenant. */
    public final String name;

    /** Positive numeric field type reported by OKKI. */
    public final long fieldType;

    /** Construct a field definition from the provider's metadata. */
    @JsonCreator
    public CustomerField(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("fieldType") long fieldType) {
        this.id = id;
        this.name = name;
        this.fieldType = fieldType;
    }
}
