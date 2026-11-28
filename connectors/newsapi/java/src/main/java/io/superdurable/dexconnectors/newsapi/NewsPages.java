// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import com.fasterxml.jackson.databind.JsonNode;

import java.time.*;
import java.util.*;

final class NewsPages {
    static ArticlePage articles(JsonNode root, long page, long size) {
        JsonNode rows = rows(root, "articles"), total = field(root, "totalResults");
        if (total == null
                || !total.isIntegralNumber()
                || !total.canConvertToLong()
                || total.longValue() < 0
                || rows.size() > size) throw new IllegalArgumentException();
        List<Article> articles = new ArrayList<>();
        for (JsonNode row : rows) {
            JsonNode source = field(row, "source");
            articles.add(
                    new Article(
                            new ArticleSource(text(source, "id"), text(source, "name")),
                            text(row, "author"),
                            text(row, "title"),
                            text(row, "description"),
                            text(row, "url"),
                            text(row, "urlToImage"),
                            timestamp(text(row, "publishedAt")),
                            text(row, "content")));
        }
        long number = Math.max(1, page);
        return new ArticlePage(
                total.longValue(),
                articles,
                number,
                total.longValue() > 0 && number <= (total.longValue() - 1) / size);
    }

    static SourcesPage sources(JsonNode root) {
        List<NewsSource> sources = new ArrayList<>();
        for (JsonNode row : rows(root, "sources"))
            sources.add(
                    new NewsSource(
                            text(row, "id"),
                            text(row, "name"),
                            text(row, "description"),
                            text(row, "url"),
                            text(row, "category"),
                            text(row, "language"),
                            text(row, "country")));
        return new SourcesPage(sources);
    }

    private static JsonNode rows(JsonNode root, String name) {
        JsonNode rows = field(root, name);
        if (!"ok".equals(text(root, "status")) || rows == null || !rows.isArray())
            throw new IllegalArgumentException();
        return rows;
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null || object.isNull()) return null;
        if (!object.isObject()) throw new IllegalArgumentException();
        JsonNode found = null;
        Iterator<Map.Entry<String, JsonNode>> fields = object.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) found = field.getValue();
        }
        return found;
    }

    private static String text(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value == null || value.isNull()) return null;
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }

    private static String timestamp(String value) {
        if (value == null) return "0001-01-01T00:00:00Z";
        if (!value.matches(
                "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.,][0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})"))
            throw new IllegalArgumentException();
        try {
            String utc =
                    OffsetDateTime.parse(
                                    value.replace(',', '.')
                                            .replaceFirst("([.][0-9]{9})[0-9]+", "$1"))
                            .toInstant()
                            .toString();
            return utc.contains(".") ? utc.replaceFirst("0+Z$", "Z") : utc;
        } catch (DateTimeException invalid) {
            throw new IllegalArgumentException("Invalid publication time");
        }
    }
}
