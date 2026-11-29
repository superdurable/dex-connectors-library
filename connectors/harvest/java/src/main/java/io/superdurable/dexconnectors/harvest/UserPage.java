// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** UserPage contains one page of users and its next cursor. */
public final class UserPage {
    /** Users are returned in Harvest's creation-date order. */
    public final List<UserRecord> users;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest UserPage value. */
    @JsonCreator
    public UserPage(
            @JsonProperty("users") List<UserRecord> users,
            @JsonProperty("nextCursor") String nextCursor) {
        this.users = users == null ? Collections.emptyList() : users;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
