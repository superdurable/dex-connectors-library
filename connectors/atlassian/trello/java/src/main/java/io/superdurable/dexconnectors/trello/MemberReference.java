// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public Trello member reference. */
public final class MemberReference {
    /** Trello member ID. */
    public final String id;

    /** Member display name when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String fullName;

    /** Member username when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String username;

    /** Construct a MemberReference from its wire fields. */
    @JsonCreator
    public MemberReference(
            @JsonProperty("id") String id,
            @JsonProperty("fullName") String fullName,
            @JsonProperty("username") String username) {
        this.id = id == null ? "" : id;
        this.fullName = fullName == null ? "" : fullName;
        this.username = username == null ? "" : username;
    }
}
