// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SearchArticlesInput selects one page of NewsAPI's everything search. */
public final class SearchArticlesInput {
    /**
     * Query is NewsAPI's keyword expression, up to 500 characters. It supports quoted phrases, +
     * and - prefixes, AND, OR, NOT, and parentheses. The connector form-encodes it.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String query;

    /**
     * SearchIn limits Query matching to title, description, or content. Empty searches all three.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> searchIn;

    /** Sources lists up to 20 NewsAPI source IDs, such as bbc-news. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> sources;

    /** Domains restricts results to these domains, such as techcrunch.com. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> domains;

    /** ExcludeDomains removes results from these domains. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> excludeDomains;

    /**
     * From is the oldest publication time, as a date such as 2026-01-05, a UTC time such as
     * 2026-01-05T07:00:00, or an RFC 3339 time. Empty uses the oldest article the plan allows.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String from;

    /** To is the newest publication time in the same forms. Empty means now. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String to;

    /** Language is one of Languages. Empty returns articles in every language. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String language;

    /**
     * SortBy is publishedAt (newest first), relevancy, or popularity. Empty uses NewsAPI's default,
     * publishedAt.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sortBy;

    /**
     * PageSize is the number of articles per page, from 1 through 100. Zero uses NewsAPI's default
     * of 100.
     */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;

    /** Page is the 1-based page number. Zero selects page 1. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the SearchArticlesInput wire value. */
    @JsonCreator
    public SearchArticlesInput(
            @JsonProperty("query") String query,
            @JsonProperty("searchIn") List<String> searchIn,
            @JsonProperty("sources") List<String> sources,
            @JsonProperty("domains") List<String> domains,
            @JsonProperty("excludeDomains") List<String> excludeDomains,
            @JsonProperty("from") String from,
            @JsonProperty("to") String to,
            @JsonProperty("language") String language,
            @JsonProperty("sortBy") String sortBy,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page) {
        this.query = query == null ? "" : query;
        this.searchIn = searchIn == null ? Collections.emptyList() : searchIn;
        this.sources = sources == null ? Collections.emptyList() : sources;
        this.domains = domains == null ? Collections.emptyList() : domains;
        this.excludeDomains = excludeDomains == null ? Collections.emptyList() : excludeDomains;
        this.from = from == null ? "" : from;
        this.to = to == null ? "" : to;
        this.language = language == null ? "" : language;
        this.sortBy = sortBy == null ? "" : sortBy;
        this.pageSize = pageSize;
        this.page = page;
    }
}
