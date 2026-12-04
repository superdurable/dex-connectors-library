// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** List snapshot recorded with the action. */
public final class ActionList {
    /** Trello list ID. */
    public final String id;

    /** List name when recorded. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Construct a ActionList from its wire fields. */
    @JsonCreator
    public ActionList(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
    }
}
