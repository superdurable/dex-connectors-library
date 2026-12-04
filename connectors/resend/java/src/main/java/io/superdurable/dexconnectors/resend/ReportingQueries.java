// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.ReportingModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class ReportingQueries {
    private ReportingQueries() {}

    private static final Set<String> METRICS =
            new HashSet<>(
                    Arrays.asList(
                            "received",
                            "delivered",
                            "complained",
                            "suppressed",
                            "bounced",
                            "bounced_transient",
                            "bounced_permanent",
                            "bounced_undetermined",
                            "opened",
                            "clicked",
                            "unsubscribed",
                            "delivery_delayed",
                            "failed",
                            "sent",
                            "unique_opened",
                            "unique_clicked",
                            "delivery_rate",
                            "open_rate",
                            "click_rate",
                            "bounce_rate",
                            "complaint_rate",
                            "unsubscribe_rate"));
    private static final java.util.regex.Pattern DATE =
            java.util.regex.Pattern.compile(
                    "([0-9]{4})-([0-9]{2})-([0-9]{2})(?:T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2})))?");

    static Query<GetUsageInput, AccountUsage> getUsage(ResendClient client) {
        return client.projectedResourceQuery(
                "getUsage",
                "found",
                new AccountUsage(null),
                input ->
                        input != null
                                        && Arrays.asList("", "daily", "monthly", "all")
                                                .contains(input.period)
                                ? "/usage"
                                : null,
                ReportingQueries::decodeUsage);
    }

    private static AccountUsage decodeUsage(GetUsageInput input, JsonNode fields) {
        if (!"usage".equals(text(field(fields, "object"))))
            throw new IllegalArgumentException("invalid usage envelope");
        JsonNode emails = object(field(fields, "emails"));
        UsageCounters daily = counters(field(emails, "daily")),
                monthly = counters(field(emails, "monthly"));
        return new AccountUsage(
                new AccountUsageEmails(
                        input.period.equals("monthly") ? null : daily,
                        input.period.equals("daily") ? null : monthly));
    }

    private static UsageCounters counters(JsonNode raw) {
        JsonNode f = object(raw), limit = field(f, "limit");
        return new UsageCounters(
                integer(field(f, "used")),
                limit == null || limit.isNull() ? null : integer(limit),
                integer(field(f, "sent")),
                integer(field(f, "received")),
                text(field(f, "resets_at")));
    }

    static Query<GetEmailMetricsInput, EmailMetrics> getEmailMetrics(ResendClient client) {
        return client.resourceQuery(
                "getEmailMetrics",
                "found",
                new EmailMetrics(null, null, null, null, null, null, null),
                ReportingQueries::metricsRoute,
                ReportingQueries::decodeMetrics);
    }

    private static String metricsRoute(GetEmailMetricsInput in) {
        if (in == null || !validDate(in.startDate) || !validDate(in.endDate)) return null;
        if (!in.timezone.isEmpty()
                && !"Local".equals(in.timezone)
                && !java.time.ZoneId.getAvailableZoneIds().contains(in.timezone)) return null;
        if (!Arrays.asList("", "hourly", "daily", "weekly", "monthly").contains(in.granularity)
                || !METRICS.containsAll(in.metrics)
                || !Arrays.asList("period", "domain", "email", "broadcast")
                        .containsAll(in.dimensions)) return null;
        if ((in.dimensions.contains("email") || !in.emailIds.isEmpty())
                && (in.dimensions.contains("broadcast") || !in.broadcastIds.isEmpty())) return null;
        Map<String, String> values = new TreeMap<>();
        values.put("start_date", in.startDate);
        values.put("end_date", in.endDate);
        values.put("timezone", in.timezone);
        values.put("granularity", in.granularity);
        values.put("metrics", String.join(",", in.metrics));
        values.put("dimensions", String.join(",", in.dimensions));
        if (!appendIDs(values, "domain_id", in.domainIds)
                || !appendIDs(values, "email_id", in.emailIds)
                || !appendIDs(values, "broadcast_id", in.broadcastIds)) return null;
        return ResourceQueryParameters.append("/emails/metrics", values);
    }

    private static boolean appendIDs(Map<String, String> values, String name, List<String> ids) {
        if (ids.size() > 100 || ids.stream().anyMatch(id -> isBlank(id) || id.contains(",")))
            return false;
        values.put(name, String.join(",", ids));
        return true;
    }

    private static boolean validDate(String value) {
        if (value.isEmpty()) return true;
        java.util.regex.Matcher date = DATE.matcher(value);
        if (!date.matches()) return false;
        try {
            java.time.LocalDate.of(part(date, 1), part(date, 2), part(date, 3));
        } catch (java.time.DateTimeException invalid) {
            return false;
        }
        return part(date, 4) < 24
                && part(date, 5) < 60
                && part(date, 6) < 60
                && part(date, 7) <= 24
                && part(date, 8) <= 60;
    }

    private static int part(java.util.regex.Matcher date, int index) {
        return date.group(index) == null ? 0 : Integer.parseInt(date.group(index));
    }

    private static EmailMetrics decodeMetrics(JsonNode fields) {
        String start = text(field(fields, "start_date")), end = text(field(fields, "end_date"));
        JsonNode rawTotals = field(fields, "totals");
        if (start.isEmpty() || end.isEmpty() || rawTotals == null || !rawTotals.isObject())
            throw new IllegalArgumentException("incomplete metrics report");
        Map<String, Double> totals = new LinkedHashMap<>();
        rawTotals
                .fields()
                .forEachRemaining(entry -> {
                    JsonNode number = untypedJSON(entry.getValue());
                    if (!number.isNull() && !number.isNumber())
                        throw new IllegalArgumentException("invalid metric total");
                    totals.put(entry.getKey(), number.asDouble());
                });
        return new EmailMetrics(
                start,
                end,
                records(field(fields, "metrics"), false, ResendClient::text),
                records(field(fields, "dimensions"), false, ResendClient::text),
                text(field(fields, "granularity")),
                totals,
                records(field(fields, "data"), false, ReportingQueries::metricRow));
    }

    private static Map<String, JsonNode> metricRow(JsonNode row) {
        Map<String, JsonNode> values = new LinkedHashMap<>();
        object(row)
                .fields()
                .forEachRemaining(
                        entry -> values.put(entry.getKey(), untypedJSON(entry.getValue())));
        return values;
    }
}
