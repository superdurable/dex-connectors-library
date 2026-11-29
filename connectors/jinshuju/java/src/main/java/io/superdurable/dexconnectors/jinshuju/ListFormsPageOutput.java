// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jinshuju;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Metadata returned by listFormsPage. */
public final class ListFormsPageOutput {
    /** total is the number of accessible forms. */
    public final long total;

    /** count is the number of forms in this page. */
    public final long count;

    /** forms are the accessible forms in this page. */
    public final List<FormMetadata> forms;

    /** next is the opaque cursor for the next page; blank means no next page. */
    public final String next;

    /** Restore ListFormsPageOutput from Dex wire fields. */
    @JsonCreator
    public ListFormsPageOutput(
            @JsonProperty("total") long total,
            @JsonProperty("count") long count,
            @JsonProperty("forms") List<FormMetadata> forms,
            @JsonProperty("next") String next) {
        this.total = total;
        this.count = count;
        this.forms = forms;
        this.next = next == null ? "" : next;
    }

    /** Public metadata for one form. */
    public static final class FormMetadata {
        /** name is the form's display name. */
        public final String name;

        /** token is the form identifier used by other Jinshuju API paths. */
        public final String token;

        /** Restore FormMetadata from Dex wire fields. */
        @JsonCreator
        public FormMetadata(
                @JsonProperty("name") String name, @JsonProperty("token") String token) {
            this.name = name == null ? "" : name;
            this.token = token == null ? "" : token;
        }
    }
}
