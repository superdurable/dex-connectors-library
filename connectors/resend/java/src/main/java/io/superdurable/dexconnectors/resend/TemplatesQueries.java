// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.TemplatesModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class TemplatesQueries {
    private TemplatesQueries() {}

    private static Template decodeTemplate(JsonNode fields) {
        return new Template(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "alias")),
                text(field(fields, "from")),
                text(field(fields, "subject")),
                text(field(fields, "status")),
                text(field(fields, "current_version_id")),
                text(field(fields, "created_at")),
                text(field(fields, "updated_at")),
                text(field(fields, "published_at")),
                flag(fields, "has_unpublished_versions"));
    }

    private static TemplatePage decodeTemplatePage(JsonNode fields) {
        return new TemplatePage(
                records(field(fields, "data"), true, row -> decodeTemplate(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetTemplateInput, Template> getTemplate(ResendClient client) {
        return client.resourceQuery(
                "getTemplate",
                "found",
                new Template("", "", "", "", "", "", "", "", "", "", false),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/templates/" + encodedSegment(input.id);
                },
                fields -> {
                    Template value = decodeTemplate(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListTemplatesInput, TemplatePage> listTemplates(ResendClient client) {
        return client.resourceQuery(
                "listTemplates",
                "listed",
                new TemplatePage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/templates" + query;
                },
                TemplatesQueries::decodeTemplatePage);
    }
}
