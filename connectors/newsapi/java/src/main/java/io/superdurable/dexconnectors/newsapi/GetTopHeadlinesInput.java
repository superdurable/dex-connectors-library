// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetTopHeadlinesInput filters one page of breaking headlines. */
public final class GetTopHeadlinesInput {
    /** Country is a two-letter ISO 3166-1 code; it cannot be combined with Sources. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String country;

    /** Category is one of HeadlineCategories; it cannot be combined with Sources. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String category;

    /** Sources lists provider source IDs; it cannot be combined with Country or Category. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> sources;

    /** Query is a keyword or phrase; blank uses the selected country, category, or sources. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String query;

    /** PageSize is 1 to 100; zero uses NewsAPI's default of 20. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;

    /** Page is 1-based; zero selects the first page. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the GetTopHeadlinesInput wire value. */
    @JsonCreator
    public GetTopHeadlinesInput(
            @JsonProperty("country") String country,
            @JsonProperty("category") String category,
            @JsonProperty("sources") List<String> sources,
            @JsonProperty("query") String query,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page) {
        this.country = country == null ? "" : country;
        this.category = category == null ? "" : category;
        this.sources = sources == null ? Collections.emptyList() : sources;
        this.query = query == null ? "" : query;
        this.pageSize = pageSize;
        this.page = page;
    }
}
