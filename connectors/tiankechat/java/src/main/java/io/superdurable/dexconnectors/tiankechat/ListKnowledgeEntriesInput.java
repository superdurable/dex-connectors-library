// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a knowledge page. Zero values use the first page and twenty entries. */
public final class ListKnowledgeEntriesInput {
    /** One-based page number, up to one million. */
    public final long page;

    /** Maximum number of entries from 1 to 100. */
    public final long limit;

    /** Select a page and limit without contacting the provider. */
    @JsonCreator
    public ListKnowledgeEntriesInput(
            @JsonProperty("page") long page, @JsonProperty("limit") long limit) {
        this.page = page;
        this.limit = limit;
    }
}
