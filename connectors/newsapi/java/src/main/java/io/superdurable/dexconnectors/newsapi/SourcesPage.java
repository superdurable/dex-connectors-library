// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SourcesPage contains the available NewsAPI publishers. */
public final class SourcesPage {
    /** Sources contains the matching publishers, possibly empty. */
    public final List<NewsSource> sources;

    /** Construct the SourcesPage wire value. */
    @JsonCreator
    public SourcesPage(@JsonProperty("sources") List<NewsSource> sources) {
        this.sources = sources == null ? Collections.emptyList() : sources;
    }
}
