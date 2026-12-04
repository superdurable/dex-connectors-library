// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.regex.Pattern;

/** Typed filters combined with AND in a bounded Confluence search. */
public final class PageSearchFilter {
    private static final Pattern ORDER_BY = Pattern.compile("(?i)\\border\\s+by\\b");

    /** Up to 50 space keys. */
    public final List<String> spaceKeys;
    /** Up to 50 labels. A match can have any of these labels. */
    public final List<String> labels;
    /** Phrase to match in the page title. */
    public final String titlePhrase;
    /** Inclusive lower bound on modification time, when supplied. */
    public final Rfc3339NanoTimestamp modifiedSince;
    /** Trusted caller-built CQL clause. Use quoteCqlString for interpolated values. */
    public final String additionalCql;
    /** lastModifiedDescending, createdDescending, or titleAscending. Blank sorts by modification. */
    public final String order;

    /** Construct a filter from its wire fields. */
    @JsonCreator
    public PageSearchFilter(@JsonProperty("spaceKeys") List<String> spaceKeys,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("titlePhrase") String titlePhrase,
            @JsonProperty("modifiedSince") Rfc3339NanoTimestamp modifiedSince,
            @JsonProperty("additionalCql") String additionalCql, @JsonProperty("order") String order) {
        this.spaceKeys = copy(spaceKeys);
        this.labels = copy(labels);
        this.titlePhrase = titlePhrase == null ? "" : titlePhrase;
        this.modifiedSince = modifiedSince;
        this.additionalCql = additionalCql == null ? "" : additionalCql;
        this.order = order == null ? "" : order;
    }

    /** Build CQL from the typed filters and validate the caller-built clause. */
    public String cql() {
        List<String> clauses = new ArrayList<>();
        clauses.add("type = page");
        addValues(clauses, "space", spaceKeys);
        addValues(clauses, "label", labels);
        String phrase = titlePhrase.trim();
        if (!phrase.isEmpty()) clauses.add("title ~ " + quoteCqlString(quote(phrase)));
        if (modifiedSince != null) {
            if (modifiedSince.isZero()) throw new IllegalArgumentException("modifiedSince must be a time");
            String date = modifiedSince.toOffsetDateTime().withOffsetSameInstant(ZoneOffset.UTC)
                    .minusHours(12).toLocalDate().toString();
            clauses.add("lastmodified >= \"" + date + "\"");
        }
        String additional = additionalCql.trim();
        if (!additional.isEmpty()) {
            validateAdditional(additional);
            clauses.add("(" + additional + ")");
        }
        return String.join(" AND ", clauses) + " ORDER BY " + ordering();
    }

    /** Quote one external CQL value. Controls and strings over 1024 characters are rejected. */
    public static String quoteCqlString(String text) {
        if (length(text) > 1024 || hasControls(text)) throw new IllegalArgumentException("Invalid Confluence CQL value");
        return quote(text);
    }

    private String ordering() {
        switch (order) {
            case "":
            case "lastModifiedDescending": return "lastmodified DESC";
            case "createdDescending": return "created DESC";
            case "titleAscending": return "title ASC";
            default: throw new IllegalArgumentException("Invalid Confluence sort order");
        }
    }

    private static void addValues(List<String> clauses, String name, List<String> rawValues) {
        if (rawValues.isEmpty()) return;
        if (rawValues.size() > 50) throw new IllegalArgumentException("Confluence filter accepts up to 50 values");
        List<String> values = new ArrayList<>();
        for (String raw : rawValues) {
            String value = raw == null ? "" : raw.trim();
            boolean isValid = name.equals("space") ? ConfluencePages.isSpaceKey(value)
                    : !value.isEmpty() && length(value) <= 255 && !value.matches("[\\s\\S]*[ \\t\\r\\n,][\\s\\S]*");
            if (!isValid) throw new IllegalArgumentException("Invalid Confluence space key or label");
            values.add(quoteCqlString(value));
        }
        clauses.add(name + " in (" + String.join(", ", values) + ")");
    }

    private static void validateAdditional(String value) {
        if (length(value) > 4096 || hasControls(value)) throw new IllegalArgumentException("Invalid additional CQL");
        StringBuilder syntax = new StringBuilder();
        int depth = 0;
        char delimiter = 0;
        boolean escaped = false;
        for (int index = 0; index < value.length(); index++) {
            char character = value.charAt(index);
            if (delimiter != 0) {
                if (escaped) escaped = false;
                else if (character == '\\') escaped = true;
                else if (character == delimiter) delimiter = 0;
                syntax.append(' ');
                continue;
            }
            if (character == '"' || character == '\'') {
                delimiter = character;
                syntax.append(' ');
            } else {
                if (character == '(') depth++;
                if (character == ')' && --depth < 0) throw new IllegalArgumentException("Unbalanced additional CQL");
                syntax.append(character);
            }
        }
        if (delimiter != 0 || depth != 0 || ORDER_BY.matcher(syntax).find())
            throw new IllegalArgumentException("additionalCql must be balanced and cannot contain ORDER BY");
    }

    static int length(String text) {
        return text.codePointCount(0, text.length());
    }

    static boolean hasControls(String text) {
        return text.chars().anyMatch(character -> character < 32 || character == 127);
    }

    private static String quote(String text) {
        return "\"" + text.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
    }

    private static List<String> copy(List<String> values) {
        return values == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(values));
    }
}
