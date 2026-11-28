// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ArticlePage is one page of matching articles in NewsAPI's order. */
public final class ArticlePage {
    /**
     * TotalResults is NewsAPI's count of all matching articles. The Developer plan returns only the
     * first 100.
     */
    public final long totalResults;

    /** Articles holds this page, possibly empty. */
    public final List<Article> articles;

    /** Page is the 1-based page this result holds. */
    public final long page;

    /** HasMore reports that TotalResults exceeds the articles up to and including this page. */
    public final boolean hasMore;

    /** Construct the ArticlePage wire value. */
    @JsonCreator
    public ArticlePage(
            @JsonProperty("totalResults") long totalResults,
            @JsonProperty("articles") List<Article> articles,
            @JsonProperty("page") long page,
            @JsonProperty("hasMore") boolean hasMore) {
        this.totalResults = totalResults;
        this.articles = articles == null ? Collections.emptyList() : articles;
        this.page = page;
        this.hasMore = hasMore;
    }
}
