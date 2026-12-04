// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListSourcesInput filters NewsAPI publishers. blank fields return all sources. */
public final class ListSourcesInput {
    /** Category is one of HeadlineCategories; blank includes every category. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String category;

    /** Language is a two-letter code from Languages; blank includes every language. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String language;

    /** Country is a lowercase two-letter ISO 3166-1 code; blank includes every country. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String country;

    /** Construct the ListSourcesInput wire value. */
    @JsonCreator
    public ListSourcesInput(
            @JsonProperty("category") String category,
            @JsonProperty("language") String language,
            @JsonProperty("country") String country) {
        this.category = category == null ? "" : category;
        this.language = language == null ? "" : language;
        this.country = country == null ? "" : country;
    }
}
