// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select public repositories owned by a GitHub account. */
public final class ListPublicRepositoriesInput {
    /** GitHub account login that owns the repositories. */
    public final String login;
    /** Maximum results. Zero uses the connection's default repository limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Construct the typed value. */
    @JsonCreator
    public ListPublicRepositoriesInput(
            @JsonProperty("login") String login,
            @JsonProperty("limit") long limit) {
        this.login = login == null ? "" : login;
        this.limit = limit;
    }
}
