// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;
import java.util.function.Function;

final class CatalogResponse {
    private CatalogResponse() {}

    static Movie movie(JsonNode record) {
        return new Movie(
                integer(record, "id"),
                text(record, "title"),
                text(record, "overview"),
                text(record, "release_date"));
    }

    static TVSeries tVSeries(JsonNode record) {
        return new TVSeries(
                integer(record, "id"),
                text(record, "name"),
                text(record, "overview"),
                text(record, "first_air_date"));
    }

    static Person person(JsonNode record) {
        return new Person(
                integer(record, "id"),
                text(record, "name"),
                text(record, "known_for_department"),
                text(record, "biography"));
    }

    static MoviePage moviePage(JsonNode record) {
        return new MoviePage(
                pageNumber(record),
                integer(record, "total_pages"),
                integer(record, "total_results"),
                results(record, CatalogResponse::movie));
    }

    static TVPage tVPage(JsonNode record) {
        return new TVPage(
                pageNumber(record),
                integer(record, "total_pages"),
                integer(record, "total_results"),
                results(record, CatalogResponse::tVSeries));
    }

    static PeoplePage peoplePage(JsonNode record) {
        return new PeoplePage(
                pageNumber(record),
                integer(record, "total_pages"),
                integer(record, "total_results"),
                results(record, CatalogResponse::person));
    }

    private static long pageNumber(JsonNode record) {
        long page = integer(record, "page");
        if (page < 1) throw new IllegalArgumentException("Missing page");
        return page;
    }

    private static <T> List<T> results(JsonNode record, Function<JsonNode, T> decode) {
        JsonNode matches = field(record, "results");
        if (matches == null || !matches.isArray())
            throw new IllegalArgumentException("Invalid results");
        List<T> items = new ArrayList<>(matches.size());
        for (JsonNode item : matches) items.add(decode.apply(item));
        return items;
    }

    private static long integer(JsonNode record, String key) {
        JsonNode node = field(record, key);
        if (node == null || node.isNull()) return 0;
        if (!node.isIntegralNumber() || !node.canConvertToLong())
            throw new IllegalArgumentException("Invalid TMDB integer");
        return node.longValue();
    }

    private static String text(JsonNode record, String key) {
        JsonNode node = field(record, key);
        if (node == null || node.isNull()) return "";
        if (!node.isTextual()) throw new IllegalArgumentException("Invalid TMDB text");
        return node.textValue();
    }

    private static JsonNode field(JsonNode record, String key) {
        if (record != null && record.isNull()) return null;
        if (record == null || !record.isObject())
            throw new IllegalArgumentException("Invalid TMDB record");
        JsonNode found = null;
        Iterator<Map.Entry<String, JsonNode>> fields = record.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (field.getKey().equalsIgnoreCase(key)) found = field.getValue();
        }
        return found;
    }
}
