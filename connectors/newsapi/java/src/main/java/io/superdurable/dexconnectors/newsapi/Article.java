// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/**
 * Article preserves NewsAPI's article fields. A pointer field is nil when NewsAPI sends null, so an
 */
public final class Article {
    /** Source identifies the publisher. */
    public final ArticleSource source;

    /** Author is the byline, or nil when NewsAPI has none. */
    public final String author;

    /** Title is the headline. */
    public final String title;

    /** Description is the article summary, or nil when NewsAPI has none. */
    public final String description;

    /** URL links to the article on the publisher's site. */
    public final String url;

    /** URLToImage links to the article's lead image, or is nil. */
    public final String urlToImage;

    /** PublishedAt is the publication time in UTC. */
    public final String publishedAt;

    /**
     * Content is NewsAPI's excerpt of the body, truncated by NewsAPI to about 200 characters, or
     * nil.
     */
    public final String content;

    /** Construct the Article wire value. */
    @JsonCreator
    public Article(
            @JsonProperty("source") ArticleSource source,
            @JsonProperty("author") String author,
            @JsonProperty("title") String title,
            @JsonProperty("description") String description,
            @JsonProperty("url") String url,
            @JsonProperty("urlToImage") String urlToImage,
            @JsonProperty("publishedAt") String publishedAt,
            @JsonProperty("content") String content) {
        this.source = source == null ? new ArticleSource(null, "") : source;
        this.author = author;
        this.title = title == null ? "" : title;
        this.description = description;
        this.url = url == null ? "" : url;
        this.urlToImage = urlToImage;
        this.publishedAt = publishedAt == null ? "0001-01-01T00:00:00Z" : publishedAt;
        this.content = content;
    }
}
