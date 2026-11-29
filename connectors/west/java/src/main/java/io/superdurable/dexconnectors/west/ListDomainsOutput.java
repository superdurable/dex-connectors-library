// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.west;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** A page of reseller domains in provider order. */
public final class ListDomainsOutput {
    /** Domains in this page. */
    public final List<Domain> domains;

    /** Page number returned by West.cn. */
    public final long page;

    /** Total pages reported by West.cn. */
    public final long totalPages;

    /** Total domains reported by West.cn. */
    public final long total;

    /** Restore the page from a Dex result. */
    @JsonCreator
    public ListDomainsOutput(
            @JsonProperty("domains") List<Domain> domains,
            @JsonProperty("page") long page,
            @JsonProperty("totalPages") long totalPages,
            @JsonProperty("total") long total) {
        this.domains = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(domains));
        this.page = page;
        this.totalPages = totalPages;
        this.total = total;
    }

    /** Registrar metadata for one domain. */
    public static final class Domain {
        /** Registered name. */
        public final String name;

        /** Provider expiration date text. */
        public final String expiresAt;

        /** Restore one domain from a Dex result. */
        @JsonCreator
        public Domain(
                @JsonProperty("name") String name, @JsonProperty("expiresAt") String expiresAt) {
            this.name = name;
            this.expiresAt = expiresAt;
        }
    }
}
