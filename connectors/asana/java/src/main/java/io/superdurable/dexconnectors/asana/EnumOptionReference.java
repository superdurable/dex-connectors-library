// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

/** EnumOptionReference identifies one option of an enum or multi-enum custom field. */
public final class EnumOptionReference {
    /** ID is the enum option's gid. */
    @JsonProperty("id")
    public final String id;

    /** Name is the option name, such as High. */
    @JsonProperty("name")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct EnumOptionReference from its wire fields. */
    @JsonCreator
    public EnumOptionReference(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
