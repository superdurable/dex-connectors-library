// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ExpensePage contains one expense page and its next cursor. */
public final class ExpensePage {
    /** Expenses are the records in this page. */
    public final List<ExpenseRecord> expenses;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest ExpensePage value. */
    @JsonCreator
    public ExpensePage(
            @JsonProperty("expenses") List<ExpenseRecord> expenses,
            @JsonProperty("nextCursor") String nextCursor) {
        this.expenses = expenses == null ? Collections.emptyList() : expenses;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
