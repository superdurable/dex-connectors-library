// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Objects;
import java.util.Set;
import java.util.StringJoiner;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** Builds COQL statements from typed Zoho CRM query inputs. */
public final class CoqlQueries {
    static final String MODIFIED_TIME = "Modified_Time";
    private static final Pattern API_NAME = Pattern.compile("[A-Za-z][A-Za-z0-9_]{0,99}");
    private static final Pattern FIELD_PATH = Pattern.compile(
            "[A-Za-z][A-Za-z0-9_]{0,99}(?:\\.[A-Za-z][A-Za-z0-9_]{0,99}){0,2}");
    private static final Pattern RECORD_ID = Pattern.compile("[0-9]{1,20}");
    private static final Pattern NUMBER = Pattern.compile("-?[0-9]{1,18}(?:\\.[0-9]{1,9})?");
    private static final Pattern DATE = Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}");
    private static final String SECONDS = "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}";
    private static final String NUMERIC_OFFSET = "[+-][0-9]{2}:[0-9]{2}";
    private static final Pattern DATETIME = Pattern.compile(SECONDS + "(?:[.,][0-9]+)?" + NUMERIC_OFFSET);
    private static final Pattern RFC3339 = Pattern.compile(SECONDS + "(?:[.,][0-9]+)?(?:Z|" + NUMERIC_OFFSET + ")");
    private static final Pattern CURSOR_TIME = Pattern.compile(SECONDS + "Z");
    private static final DateTimeFormatter UTC_SECONDS = DateTimeFormatter.ofPattern("uuuu-MM-dd'T'HH:mm:ss", Locale.ROOT);
    private static final int MAX_COQL_DEPTH = 100_000;

    private CoqlQueries() {}

    /**
     * Render one find-records statement with a stable record-ID tie break.
     *
     * @param input the selected module, fields, conditions, and paging options
     * @return a COQL statement for the Zoho CRM record endpoint
     * @throws IllegalArgumentException if a selector, literal, or page bound is invalid
     */
    public static String findRecords(FindRecordsInput input) {
        Objects.requireNonNull(input, "find records input");
        requireApiName(input.module);
        validateFields(input.fields, 1, true);
        int limit = pageSize(input.limit, 10);
        if (input.offset < 0 || input.offset > MAX_COQL_DEPTH - limit)
            throw invalid("Invalid COQL offset");
        return select(input.module, input.fields, conditions(input.conditions),
                orderBy(input.sort), input.offset, limit);
    }

    /**
     * Render one modified-records statement using a timestamp or continuation cursor.
     *
     * @param input the selected module, fields, and starting point
     * @return a statement ordered by modification time and record ID
     * @throws IllegalArgumentException if the field selection, cursor, or page bound is invalid
     */
    public static String listModifiedRecords(ListModifiedRecordsInput input) {
        Objects.requireNonNull(input, "modified records input");
        requireApiName(input.module);
        validateFields(input.fields, 1, true);
        List<String> fields = new ArrayList<>(input.fields);
        if (!fields.contains(MODIFIED_TIME)) fields.add(MODIFIED_TIME);
        validateFields(fields, 1, true);
        RecordWatermark watermark = RecordWatermark.start(input);
        return select(input.module, fields, watermark.where(),
                MODIFIED_TIME + " asc, id asc", 0, pageSize(input.limit, 100));
    }

    static int pageSize(int limit, int fallback) {
        int actual = limit == 0 ? fallback : limit;
        if (actual < 1 || actual > 200) throw invalid("Invalid COQL page size");
        return actual;
    }

    static void requireApiName(String value) {
        if (!isApiName(value)) throw invalid("Invalid Zoho CRM API name");
    }

    static boolean isApiName(String value) {
        return matches(API_NAME, value);
    }

    static boolean isRecordId(String value) {
        return matches(RECORD_ID, value);
    }

    static boolean isFieldPath(String value) {
        return matches(FIELD_PATH, value);
    }

    static void validateFields(List<String> names, int minimum, boolean allowsLookup) {
        if (names.size() < minimum || names.size() > 50) throw invalid("Invalid number of Zoho CRM fields");
        Set<String> seen = new HashSet<>();
        Pattern allowed = allowsLookup ? FIELD_PATH : API_NAME;
        for (String name : names) {
            if (!matches(allowed, name) || !seen.add(name)) throw invalid("Invalid or duplicate Zoho CRM field");
        }
    }

    static OffsetDateTime parseRecordTime(String value) {
        return parseTime(value, RFC3339);
    }

    static OffsetDateTime parseCursorTime(String value) {
        return parseTime(value, CURSOR_TIME);
    }

    static String formatUtcSeconds(OffsetDateTime timestamp) {
        return UTC_SECONDS.format(timestamp.withOffsetSameInstant(ZoneOffset.UTC));
    }

    private static String conditions(List<RecordCondition> conditions) {
        if (conditions.isEmpty() || conditions.size() > 10)
            throw invalid("Invalid number of COQL conditions");
        String expression = condition(conditions.get(0));
        for (int index = 1; index < conditions.size(); index++) {
            expression = "(" + expression + " and " + condition(conditions.get(index)) + ")";
        }
        return expression;
    }

    private static String condition(RecordCondition condition) {
        if (condition == null || !isFieldPath(condition.field)) throw invalid("Invalid COQL condition field");
        CoqlValue value = condition.value;
        String prefix = condition.field + " " + condition.operator;
        switch (condition.operator) {
            case "is null":
            case "is not null":
                if (value != null) throw invalid("Null comparators take no value");
                return prefix;
            case "in":
            case "not in":
                if (value == null || !isListKind(value.kind)) throw invalid("COQL membership needs a list value");
                break;
            case "=":
            case "!=":
                if (value == null || isListKind(value.kind)) throw invalid("COQL equality needs a scalar value");
                break;
            case ">":
            case ">=":
            case "<":
            case "<=":
                if (value == null || !isOrderedKind(value.kind))
                    throw invalid("COQL ordering needs a number, date, or datetime");
                break;
            default:
                throw invalid("Unsupported COQL comparator");
        }
        return prefix + " " + literal(value);
    }

    private static String literal(CoqlValue value) {
        switch (value.kind) {
            case "text":
                return quoted(value.text);
            case "textList":
            case "recordIdList":
                return listLiteral(value);
            case "number":
                if (!matches(NUMBER, value.text)) throw invalid("Invalid COQL decimal literal");
                return value.text;
            case "boolean":
                return Boolean.toString(value.booleanValue);
            case "date":
                if (!matches(DATE, value.text)) throw invalid("Invalid COQL date");
                try {
                    LocalDate.parse(value.text);
                } catch (DateTimeParseException malformed) {
                    throw invalid("Invalid COQL date");
                }
                return quoted(value.text);
            case "dateTime":
                parseTime(value.text, DATETIME);
                return quoted(value.text);
            case "recordId":
                if (!isRecordId(value.text)) throw invalid("Invalid COQL record ID");
                return quoted(value.text);
            default:
                throw invalid("Unsupported COQL value kind");
        }
    }

    private static String listLiteral(CoqlValue value) {
        if (value.texts.isEmpty() || value.texts.size() > 100) throw invalid("Invalid COQL list length");
        StringJoiner entries = new StringJoiner(", ", "(", ")");
        for (String entry : value.texts) {
            if ("recordIdList".equals(value.kind) && !isRecordId(entry))
                throw invalid("Invalid COQL record ID");
            entries.add(quoted(entry));
        }
        return entries.toString();
    }

    private static String quoted(String value) {
        if (value == null || value.isEmpty() || value.codePointCount(0, value.length()) > 1_000
                || !StandardCharsets.UTF_8.newEncoder().canEncode(value)
                || value.codePoints().anyMatch(point -> point == '\'' || point == '\\' || Character.isISOControl(point)))
            throw invalid("Invalid COQL quoted literal");
        return "'" + value + "'";
    }

    private static String select(String module, List<String> fields, String where,
            String order, int offset, int limit) {
        String selected = fields.stream().filter(field -> !"id".equals(field)).collect(Collectors.joining(", "));
        return "select " + (selected.isEmpty() ? "id" : selected) + " from " + module + " where " + where
                + " order by " + order + " limit " + offset + ", " + limit;
    }

    private static String orderBy(RecordSort sort) {
        if (sort == null) return "id asc";
        if (!isFieldPath(sort.field)) throw invalid("Invalid COQL sort field");
        String direction = sort.isDescending ? " desc" : " asc";
        return "id".equals(sort.field) ? "id" + direction : sort.field + direction + ", id asc";
    }

    private static boolean isOrderedKind(String kind) {
        return "number".equals(kind) || "date".equals(kind) || "dateTime".equals(kind);
    }

    private static boolean isListKind(String kind) {
        return "textList".equals(kind) || "recordIdList".equals(kind);
    }

    private static boolean matches(Pattern pattern, String value) {
        return value != null && pattern.matcher(value).matches();
    }

    private static OffsetDateTime parseTime(String value, Pattern pattern) {
        if (!matches(pattern, value)) throw invalid("Invalid Zoho CRM timestamp");
        String adjusted = value.replace(',', '.');
        int fraction = adjusted.indexOf('.');
        if (fraction != -1) {
            int end = fraction + 1;
            while (end < adjusted.length() && adjusted.charAt(end) >= '0' && adjusted.charAt(end) <= '9') end++;
            if (end - fraction > 10) adjusted = adjusted.substring(0, fraction + 10) + adjusted.substring(end);
        }
        try {
            return OffsetDateTime.parse(adjusted);
        } catch (DateTimeParseException malformed) {
            throw invalid("Invalid Zoho CRM timestamp");
        }
    }

    private static IllegalArgumentException invalid(String message) {
        return new IllegalArgumentException(message);
    }
}
