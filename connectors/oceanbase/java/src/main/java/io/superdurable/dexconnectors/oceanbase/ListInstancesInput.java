// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListInstancesInput selects a one-based page and number of instances per page. */
public final class ListInstancesInput {
    /** PageNumber defaults to 1 when omitted; valid values are positive. */
    public final long pageNumber;

    /** PageSize defaults to 10 when omitted; valid values are 1 through 100. */
    public final long pageSize;

    /**
     * Restore the declared fields from Dex.
     *
     * @param pageNumber PageNumber defaults to 1 when omitted; valid values are positive.
     * @param pageSize PageSize defaults to 10 when omitted; valid values are 1 through 100.
     */
    @JsonCreator
    public ListInstancesInput(
            @JsonProperty("pageNumber") long pageNumber, @JsonProperty("pageSize") long pageSize) {
        this.pageNumber = pageNumber;
        this.pageSize = pageSize;
    }
}
