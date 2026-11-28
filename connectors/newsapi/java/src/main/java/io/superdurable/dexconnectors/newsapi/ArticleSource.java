// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ArticleSource names an article's publisher. */
public final class ArticleSource {
    /** ID is NewsAPI's source ID, such as bbc-news, or nil for a publisher without one. */
    public final String id;

    /** Name is the publisher's display name. */
    public final String name;

    /** Construct the ArticleSource wire value. */
    @JsonCreator
    public ArticleSource(@JsonProperty("id") String id, @JsonProperty("name") String name) {
        this.id = id;
        this.name = name == null ? "" : name;
    }
}
