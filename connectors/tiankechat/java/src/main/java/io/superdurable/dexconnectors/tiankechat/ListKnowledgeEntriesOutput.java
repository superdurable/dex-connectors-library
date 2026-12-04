// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Provider pagination counts and public knowledge entry metadata. */
public final class ListKnowledgeEntriesOutput {
    /** Entries in provider order, or empty on a failure branch. */
    public final List<KnowledgeEntry> entries;

    /** Total matching entries across pages. */
    public final long total;

    /** One-based page number reported by TiankeChat. */
    public final long page;

    /** Page size reported by TiankeChat. */
    public final long limit;

    /** Restore one knowledge page. */
    @JsonCreator
    public ListKnowledgeEntriesOutput(
            @JsonProperty("entries") List<KnowledgeEntry> entries,
            @JsonProperty("total") long total,
            @JsonProperty("page") long page,
            @JsonProperty("limit") long limit) {
        this.entries = entries;
        this.total = total;
        this.page = page;
        this.limit = limit;
    }

    /** Knowledge entry metadata without the question or answer. */
    public static final class KnowledgeEntry {
        /** Positive provider identifier. */
        public final long id;

        /** Provider category, or an empty string when absent. */
        public final String category;

        /** Whether the entry is active. */
        public final boolean active;

        /** Non-negative number of matches. */
        public final long hitCount;

        /** Restore one entry from the provider projection. */
        @JsonCreator
        public KnowledgeEntry(
                @JsonProperty("id") long id,
                @JsonProperty("category") String category,
                @JsonProperty("active") boolean active,
                @JsonProperty("hitCount") long hitCount) {
            this.id = id;
            this.category = category;
            this.active = active;
            this.hitCount = hitCount;
        }
    }
}
