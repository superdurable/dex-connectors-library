// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** text fields are untrusted provider text with HTML removed. */
public final class PageMetadata {
    /** FinalURL is the https URL that served the page after redirects. */
    public final String finalUrl;

    /** Title is the page's title element as plain text, at most 500 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /** Description is the meta name=description content, at most 1000 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** CanonicalURL is the absolute link rel=canonical URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String canonicalUrl;

    /** OpenGraph holds the page's og: properties. */
    public final OpenGraphMetadata openGraph;

    /** ArticlePublishedAt is the article:published_time property in UTC. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String articlePublishedAt;

    /** ArticleModifiedAt is the article:modified_time property in UTC. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String articleModifiedAt;

    /**
     * StructuredData holds the headline and dates of the page's first JSON-LD article, or of its
     * first JSON-LD node with a headline or date when it declares no article type.
     */
    public final StructuredDataMetadata structuredData;

    /**
     * PublishedAt is the best publication time: ArticlePublishedAt, else
     * StructuredData.DatePublished.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String publishedAt;

    /**
     * ModifiedAt is the best modification time: ArticleModifiedAt, else
     * StructuredData.DateModified, else the og:updated_time property.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String modifiedAt;

    /**
     * IsTruncated reports that the page was longer than maxPageBytes and only its prefix was read.
     */
    public final boolean isTruncated;

    /** FetchedAt is the UTC time the Worker read the page. */
    public final String fetchedAt;

    /** Construct the typed PageMetadata value. */
    @JsonCreator
    public PageMetadata(
            @JsonProperty("finalUrl") String finalUrl,
            @JsonProperty("title") String title,
            @JsonProperty("description") String description,
            @JsonProperty("canonicalUrl") String canonicalUrl,
            @JsonProperty("openGraph") OpenGraphMetadata openGraph,
            @JsonProperty("articlePublishedAt") String articlePublishedAt,
            @JsonProperty("articleModifiedAt") String articleModifiedAt,
            @JsonProperty("structuredData") StructuredDataMetadata structuredData,
            @JsonProperty("publishedAt") String publishedAt,
            @JsonProperty("modifiedAt") String modifiedAt,
            @JsonProperty("isTruncated") boolean isTruncated,
            @JsonProperty("fetchedAt") String fetchedAt) {
        this.finalUrl = finalUrl == null ? "" : finalUrl;
        this.title = title == null ? "" : title;
        this.description = description == null ? "" : description;
        this.canonicalUrl = canonicalUrl == null ? "" : canonicalUrl;
        this.openGraph = openGraph == null ? OpenGraphMetadata.empty() : openGraph;
        this.articlePublishedAt = articlePublishedAt == null ? "" : articlePublishedAt;
        this.articleModifiedAt = articleModifiedAt == null ? "" : articleModifiedAt;
        this.structuredData =
                structuredData == null ? StructuredDataMetadata.empty() : structuredData;
        this.publishedAt = publishedAt == null ? "" : publishedAt;
        this.modifiedAt = modifiedAt == null ? "" : modifiedAt;
        this.isTruncated = isTruncated;
        this.fetchedAt = fetchedAt == null ? "0001-01-01T00:00:00Z" : fetchedAt;
    }

    static PageMetadata empty() {
        return new PageMetadata(
                null, null, null, null, null, null, null, null, null, null, false, null);
    }
}
