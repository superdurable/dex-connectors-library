// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListProjectsInput selects a one-based page and number of projects per page. */
public final class ListProjectsInput {
    /** Page defaults to 1 when omitted; valid values are positive. */
    public final long page;

    /** PageSize defaults to 10 when omitted; valid values are 1 through 100. */
    public final long pageSize;

    /**
     * Restore the declared fields from Dex.
     *
     * @param page Page defaults to 1 when omitted; valid values are positive.
     * @param pageSize PageSize defaults to 10 when omitted; valid values are 1 through 100.
     */
    @JsonCreator
    public ListProjectsInput(
            @JsonProperty("page") long page, @JsonProperty("pageSize") long pageSize) {
        this.page = page;
        this.pageSize = pageSize;
    }
}
