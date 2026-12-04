// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import com.fasterxml.jackson.annotation.*;

/** rendering as HTML. */
public final class Page {
    /** FinalURL is the https URL that served the page after redirects. */
    public final String finalUrl;

    /**
     * StatusCode is the HTTP status of the final response: a 2xx status, or 304 for notModified.
     */
    public final int statusCode;

    /**
     * ContentType is the media type the page was read as: text/html, application/xhtml+xml, or
     * text/plain. A response without a Content-Type header is read as text/html. It is empty for
     * notModified.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String contentType;

    /**
     * Title is the page's title element as plain text, else its og:title, at most 500 code points.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String title;

    /**
     * Description is the meta name=description content, else og:description, at most 1000 code
     * points.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** SiteName is the og:site_name property, at most 200 code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String siteName;

    /** CanonicalURL is the absolute link rel=canonical URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String canonicalUrl;

    /**
     * PublishedAt is the article:published_time property in UTC, else the JSON-LD article
     * datePublished.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String publishedAt;

    /**
     * Text is the page's readable text with paragraphs separated by one blank line and a line break
     * inside a paragraph kept as one newline. HTML text comes from the article element with the
     * most text, else the main element with the most text, else the whole page, without script,
     * style, noscript, template, svg, math, iframe, title, nav, header, footer, aside, button,
     * select, and textarea content; other whitespace runs collapse to one space. A plain-text page
     * is returned with only its surrounding whitespace trimmed. Text is cut to maxTextCharacters,
     * preferring a word boundary, and a cut text ends with an ellipsis that counts toward the
     * bound.
     */
    public final String text;

    /** IsTextTruncated reports that Text was cut to maxTextCharacters. */
    public final boolean isTextTruncated;

    /**
     * ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent
     * none.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String etag;

    /**
     * LastModified is the response's Last-Modified header. Pass it as the next read's lastModified.
     * Empty when the site sent none.
     */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String lastModified;

    /** FetchedAt is the UTC time the Worker read the page. */
    public final String fetchedAt;

    /** Construct the typed Page value. */
    @JsonCreator
    public Page(
            @JsonProperty("finalUrl") String finalUrl,
            @JsonProperty("statusCode") int statusCode,
            @JsonProperty("contentType") String contentType,
            @JsonProperty("title") String title,
            @JsonProperty("description") String description,
            @JsonProperty("siteName") String siteName,
            @JsonProperty("canonicalUrl") String canonicalUrl,
            @JsonProperty("publishedAt") String publishedAt,
            @JsonProperty("text") String text,
            @JsonProperty("isTextTruncated") boolean isTextTruncated,
            @JsonProperty("etag") String etag,
            @JsonProperty("lastModified") String lastModified,
            @JsonProperty("fetchedAt") String fetchedAt) {
        this.finalUrl = finalUrl == null ? "" : finalUrl;
        this.statusCode = statusCode;
        this.contentType = contentType == null ? "" : contentType;
        this.title = title == null ? "" : title;
        this.description = description == null ? "" : description;
        this.siteName = siteName == null ? "" : siteName;
        this.canonicalUrl = canonicalUrl == null ? "" : canonicalUrl;
        this.publishedAt = publishedAt == null ? "" : publishedAt;
        this.text = text == null ? "" : text;
        this.isTextTruncated = isTextTruncated;
        this.etag = etag == null ? "" : etag;
        this.lastModified = lastModified == null ? "" : lastModified;
        this.fetchedAt = fetchedAt == null ? "0001-01-01T00:00:00Z" : fetchedAt;
    }

    static Page empty() {
        return new Page(null, 0, null, null, null, null, null, null, null, false, null, null, null);
    }
}
