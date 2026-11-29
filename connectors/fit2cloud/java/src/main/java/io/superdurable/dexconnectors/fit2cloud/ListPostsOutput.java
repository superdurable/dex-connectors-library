// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fit2cloud;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of post metadata. */
public final class ListPostsOutput {
    /** posts are the returned articles in provider order. */
    public final List<PostSummary> posts;

    /** nextPage is the next one-based page number, or zero if the page is terminal. */
    public final long nextPage;

    /** Restore ListPostsOutput from Dex wire fields. */
    @JsonCreator
    public ListPostsOutput(
            @JsonProperty("posts") List<PostSummary> posts,
            @JsonProperty("nextPage") long nextPage) {
        this.posts = posts;
        this.nextPage = nextPage;
    }

    /** Public provider metadata for one post. */
    public static final class PostSummary {
        /** name is the stable Halo metadata name. */
        public final String name;

        /** title is the article title. */
        public final String title;

        /** slug is the article URL slug. */
        public final String slug;

        /** published reports whether the article is published. */
        public final boolean published;

        /** visibility is PUBLIC, INTERNAL, or PRIVATE. */
        public final String visibility;

        /** Restore PostSummary from Dex wire fields. */
        @JsonCreator
        public PostSummary(
                @JsonProperty("name") String name,
                @JsonProperty("title") String title,
                @JsonProperty("slug") String slug,
                @JsonProperty("published") boolean published,
                @JsonProperty("visibility") String visibility) {
            this.name = name == null ? "" : name;
            this.title = title == null ? "" : title;
            this.slug = slug == null ? "" : slug;
            this.published = published;
            this.visibility = visibility == null ? "" : visibility;
        }
    }
}
