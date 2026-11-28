// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** NewsSource is one NewsAPI publisher. */
public final class NewsSource {
    /** ID is the source ID accepted by headline and article queries. */
    public final String id;

    /** Name is the publisher's display name. */
    public final String name;

    /** Description is the publisher's summary. */
    public final String description;

    /** URL is the publisher's home page. */
    public final String url;

    /** Category describes the publisher's news topic. */
    public final String category;

    /** Language is its publication language code. */
    public final String language;

    /** Country is its country code. */
    public final String country;

    /** Construct the NewsSource wire value. */
    @JsonCreator
    public NewsSource(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("description") String description,
            @JsonProperty("url") String url,
            @JsonProperty("category") String category,
            @JsonProperty("language") String language,
            @JsonProperty("country") String country) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.description = description == null ? "" : description;
        this.url = url == null ? "" : url;
        this.category = category == null ? "" : category;
        this.language = language == null ? "" : language;
        this.country = country == null ? "" : country;
    }
}
