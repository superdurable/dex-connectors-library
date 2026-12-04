// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.time.format.DateTimeParseException;
import java.util.*;
import java.util.regex.Pattern;

/** NewsAPI query validation and form encoding. */
final class NewsFilters {
    private static final List<String> CATEGORIES =
            Arrays.asList(
                    "business",
                    "entertainment",
                    "general",
                    "health",
                    "science",
                    "sports",
                    "technology");
    private static final List<String> LANGUAGES =
            Arrays.asList(
                    "ar", "de", "en", "es", "fr", "he", "it", "nl", "no", "pt", "ru", "sv", "ud",
                    "zh");
    private static final Pattern SOURCE = Pattern.compile("[a-z0-9][a-z0-9-]{0,99}");
    private static final Pattern DOMAIN =
            Pattern.compile("[A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?");
    private final Map<String, String> parameters = new TreeMap<>();

    static String search(SearchArticlesInput input) {
        NewsFilters filters = new NewsFilters();
        String query = input.query;
        boolean blank =
                query.codePoints()
                        .allMatch(c ->
                                Character.isWhitespace(c) || Character.isSpaceChar(c) || c == 0x85);
        require(
                query.codePointCount(0, query.length()) <= 500
                        && (!blank || !input.sources.isEmpty() || !input.domains.isEmpty()));
        if (!blank) filters.put("q", query);
        require(Arrays.asList("title", "description", "content").containsAll(input.searchIn));
        filters.put("searchIn", String.join(",", input.searchIn));
        require(input.sources.size() <= 20);
        filters.list("sources", input.sources, SOURCE);
        filters.list("domains", input.domains, DOMAIN);
        filters.list("excludeDomains", input.excludeDomains, DOMAIN);
        Instant from = time(input.from), to = time(input.to);
        require(from == null || to == null || !from.isAfter(to));
        filters.put("from", input.from);
        filters.put("to", input.to);
        filters.choice("language", input.language, LANGUAGES);
        filters.choice(
                "sortBy", input.sortBy, Arrays.asList("publishedAt", "relevancy", "popularity"));
        filters.pagination(input.page, input.pageSize);
        return filters.path("/everything");
    }

    static String headlines(GetTopHeadlinesInput input) {
        NewsFilters filters = location(input.country, input.category);
        if (!input.sources.isEmpty()) {
            require(filters.parameters.isEmpty() && input.sources.size() <= 20);
            filters.list("sources", input.sources, SOURCE);
        }
        require(input.query.getBytes(StandardCharsets.UTF_8).length <= 500);
        require(
                !filters.parameters.isEmpty()
                        || input.query
                                .codePoints()
                                .anyMatch(c ->
                                        !(Character.isWhitespace(c)
                                                || Character.isSpaceChar(c)
                                                || c == 0x85)));
        filters.put("q", input.query);
        filters.pagination(input.page, input.pageSize);
        return filters.path("/top-headlines");
    }

    static String sources(ListSourcesInput input) {
        NewsFilters filters = location(input.country, input.category);
        filters.choice("language", input.language, LANGUAGES);
        return filters.path("/top-headlines/sources");
    }

    private static NewsFilters location(String country, String category) {
        NewsFilters filters = new NewsFilters();
        require(
                country.isEmpty()
                        || (country.getBytes(StandardCharsets.UTF_8).length == 2
                                && country.equals(country.toLowerCase(Locale.ROOT))));
        filters.put("country", country);
        filters.choice("category", category, CATEGORIES);
        return filters;
    }

    private static Instant time(String value) {
        if (value.isEmpty()) return null;
        try {
            if (value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"))
                return LocalDate.parse(value).atStartOfDay().toInstant(ZoneOffset.UTC);
            if (!value.matches(
                    "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.,][0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})?"))
                throw new IllegalArgumentException();
            String datetime = value.replace(',', '.').replaceFirst("([.][0-9]{9})[0-9]+", "$1");
            return datetime.endsWith("Z") || datetime.substring(19).matches(".*[+-].*")
                    ? OffsetDateTime.parse(datetime).toInstant()
                    : LocalDateTime.parse(datetime).toInstant(ZoneOffset.UTC);
        } catch (DateTimeParseException invalid) {
            throw new IllegalArgumentException("Invalid news search time");
        }
    }

    private void pagination(long page, long size) {
        require(page >= 0 && size >= 0 && size <= 100);
        if (page > 0) put("page", Long.toString(page));
        if (size > 0) put("pageSize", Long.toString(size));
    }

    private void list(String key, List<String> values, Pattern pattern) {
        require(
                values.stream()
                        .allMatch(value -> value != null && pattern.matcher(value).matches()));
        put(key, String.join(",", values));
    }

    private void choice(String name, String value, List<String> allowed) {
        require(value.isEmpty() || allowed.contains(value));
        put(name, value);
    }

    private void put(String key, String value) {
        if (!value.isEmpty()) parameters.put(key, value);
    }

    private static void require(boolean condition) {
        if (!condition) throw new IllegalArgumentException("Invalid NewsAPI filters");
    }

    private String path(String endpoint) {
        StringJoiner query = new StringJoiner("&");
        parameters.forEach((key, value) -> {
            try {
                query.add(key + "=" + URLEncoder.encode(value, "UTF-8"));
            } catch (java.io.UnsupportedEncodingException impossible) {
                throw new AssertionError(impossible);
            }
        });
        return parameters.isEmpty() ? endpoint : endpoint + "?" + query;
    }
}
