// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A Trello board label. */
public final class Label {
    /** Trello label ID. */
    public final String id;

    /** Label name when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Label color when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String color;

    /** Construct a Label from its wire fields. */
    @JsonCreator
    public Label(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("color") String color) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.color = color == null ? "" : color;
    }
}
