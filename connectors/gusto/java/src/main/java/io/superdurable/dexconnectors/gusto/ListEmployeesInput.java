// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.annotation.*;

/** Selects one page of employees for an authorized company. */
public final class ListEmployeesInput {
    /** Gusto company UUID. */
    public final String companyId;

    /** Positive one-based page number. */
    public final long page;

    /** Maximum requested employees per page, from 1 to 100. */
    public final long perPage;

    /** Construct a ListEmployeesInput value for a Dex Flow. */
    @JsonCreator
    public ListEmployeesInput(
            @JsonProperty("companyId") String companyId,
            @JsonProperty("page") long page,
            @JsonProperty("perPage") long perPage) {
        this.companyId = companyId;
        this.page = page;
        this.perPage = perPage;
    }
}
