// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend Templates queries. */
public final class TemplatesModels {
    private TemplatesModels() {}

    /** Resend fields for GetTemplateInput. */
    public static final class GetTemplateInput {
        /** ID is the template ID or alias. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetTemplateInput from its wire fields. */
        @JsonCreator
        public GetTemplateInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for Template. */
    public static final class Template {
        /** ID is the template ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the template name. */
        @JsonProperty("name")
        public final String name;

        /** Alias is the optional lookup alias. */
        @JsonProperty("alias")
        public final String alias;

        /** From is the optional verified sender. */
        @JsonProperty("from")
        public final String from;

        /** Subject is the optional subject. */
        @JsonProperty("subject")
        public final String subject;

        /** Status is draft or published. */
        @JsonProperty("status")
        public final String status;

        /** CurrentVersionID is the active version ID. */
        @JsonProperty("current_version_id")
        public final String currentVersionId;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** UpdatedAt is the most recent update timestamp. */
        @JsonProperty("updated_at")
        public final String updatedAt;

        /** PublishedAt is the optional publication timestamp. */
        @JsonProperty("published_at")
        public final String publishedAt;

        /** HasUnpublishedVersions reports whether a draft differs from the published version. */
        @JsonProperty("has_unpublished_versions")
        public final boolean hasUnpublishedVersions;

        /** Construct Template from its wire fields. */
        @JsonCreator
        public Template(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("alias") String alias,
                @JsonProperty("from") String from,
                @JsonProperty("subject") String subject,
                @JsonProperty("status") String status,
                @JsonProperty("current_version_id") String currentVersionId,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("updated_at") String updatedAt,
                @JsonProperty("published_at") String publishedAt,
                @JsonProperty("has_unpublished_versions") boolean hasUnpublishedVersions) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.alias = alias == null ? "" : alias;
            this.from = from == null ? "" : from;
            this.subject = subject == null ? "" : subject;
            this.status = status == null ? "" : status;
            this.currentVersionId = currentVersionId == null ? "" : currentVersionId;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.updatedAt = updatedAt == null ? "" : updatedAt;
            this.publishedAt = publishedAt == null ? "" : publishedAt;
            this.hasUnpublishedVersions = hasUnpublishedVersions;
        }
    }

    /** Resend fields for ListTemplatesInput. */
    public static final class ListTemplatesInput {
        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive template cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListTemplatesInput from its wire fields. */
        @JsonCreator
        public ListTemplatesInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for TemplatePage. */
    public static final class TemplatePage {
        /** Data contains safe template metadata. */
        @JsonProperty("data")
        public final List<Template> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct TemplatePage from its wire fields. */
        @JsonCreator
        public TemplatePage(
                @JsonProperty("data") List<Template> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
