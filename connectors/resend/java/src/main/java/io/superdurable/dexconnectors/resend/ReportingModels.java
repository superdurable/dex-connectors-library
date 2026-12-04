// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

/** Inputs and results for Resend Reporting queries. */
public final class ReportingModels {
    private ReportingModels() {}

    /** Encodes a binary64 total in the same decimal representation as the Go provider contract. */
    public static final class MetricTotalSerializer
            extends com.fasterxml.jackson.databind.JsonSerializer<Double> {
        @Override
        public void serialize(
                Double value,
                com.fasterxml.jackson.core.JsonGenerator target,
                com.fasterxml.jackson.databind.SerializerProvider provider)
                throws java.io.IOException {
            target.writeTree(
                    ResendClient.untypedJSON(
                            com.fasterxml.jackson.databind.node.DoubleNode.valueOf(value)));
        }
    }

    /** Selects the current account's usage counters. */
    public static final class GetUsageInput {
        /** Period is all, daily, or monthly; blank means all. */
        @JsonProperty("period")
        public final String period;

        /** Construct GetUsageInput from its wire fields. */
        @JsonCreator
        public GetUsageInput(@JsonProperty("period") String period) {
            this.period = period == null ? "" : period;
        }
    }

    /** Filters aggregate email metrics. */
    public static final class GetEmailMetricsInput {
        /** StartDate is the inclusive ISO 8601 date or datetime; blank uses Resend's default. */
        @JsonProperty("startDate")
        public final String startDate;

        /** EndDate is the exclusive ISO 8601 date or datetime; blank means now. */
        @JsonProperty("endDate")
        public final String endDate;

        /** Timezone is an IANA timezone; blank uses UTC. */
        @JsonProperty("timezone")
        public final String timezone;

        /** Granularity is hourly, daily, weekly, or monthly; blank uses daily. */
        @JsonProperty("granularity")
        public final String granularity;

        /** Metrics names the requested measures; empty uses all available measures. */
        @JsonProperty("metrics")
        public final List<String> metrics;

        /** Dimensions names period, domain, email, or broadcast groupings. */
        @JsonProperty("dimensions")
        public final List<String> dimensions;

        /** DomainIDs filters to at most 100 sending domain IDs. */
        @JsonProperty("domainIds")
        public final List<String> domainIds;

        /** EmailIDs filters to at most 100 email IDs. */
        @JsonProperty("emailIds")
        public final List<String> emailIds;

        /** BroadcastIDs filters to at most 100 broadcast IDs. */
        @JsonProperty("broadcastIds")
        public final List<String> broadcastIds;

        /** Construct GetEmailMetricsInput from its wire fields. */
        @JsonCreator
        public GetEmailMetricsInput(
                @JsonProperty("startDate") String startDate,
                @JsonProperty("endDate") String endDate,
                @JsonProperty("timezone") String timezone,
                @JsonProperty("granularity") String granularity,
                @JsonProperty("metrics") List<String> metrics,
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("domainIds") List<String> domainIds,
                @JsonProperty("emailIds") List<String> emailIds,
                @JsonProperty("broadcastIds") List<String> broadcastIds) {
            this.startDate = startDate == null ? "" : startDate;
            this.endDate = endDate == null ? "" : endDate;
            this.timezone = timezone == null ? "" : timezone;
            this.granularity = granularity == null ? "" : granularity;
            this.metrics = metrics == null ? Collections.emptyList() : metrics;
            this.dimensions = dimensions == null ? Collections.emptyList() : dimensions;
            this.domainIds = domainIds == null ? Collections.emptyList() : domainIds;
            this.emailIds = emailIds == null ? Collections.emptyList() : emailIds;
            this.broadcastIds = broadcastIds == null ? Collections.emptyList() : broadcastIds;
        }
    }

    /** Reports message counts in one period. */
    public static final class UsageCounters {
        /** Used is sent plus received messages. */
        @JsonProperty("used")
        public final long used;

        /** Limit is nil when the period has no configured limit. */
        @JsonProperty("limit")
        public final Long limit;

        /** Sent is the number of outbound messages. */
        @JsonProperty("sent")
        public final long sent;

        /** Received is the number of inbound messages. */
        @JsonProperty("received")
        public final long received;

        /** ResetsAt is the daily counter reset timestamp, when present. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("resets_at")
        public final String resetsAt;

        /** Construct UsageCounters from its wire fields. */
        @JsonCreator
        public UsageCounters(
                @JsonProperty("used") long used,
                @JsonProperty("limit") Long limit,
                @JsonProperty("sent") long sent,
                @JsonProperty("received") long received,
                @JsonProperty("resets_at") String resetsAt) {
            this.used = used;
            this.limit = limit;
            this.sent = sent;
            this.received = received;
            this.resetsAt = resetsAt == null ? "" : resetsAt;
        }
    }

    /** Email usage counters for the current day and month. */
    public static final class AccountUsageEmails {
        /** Daily reports the current day’s counters. */
        @JsonProperty("daily")
        public final UsageCounters daily;

        /** Monthly reports the current billing period’s counters. */
        @JsonProperty("monthly")
        public final UsageCounters monthly;

        /** Construct AccountUsageEmails from its wire fields. */
        @JsonCreator
        public AccountUsageEmails(
                @JsonProperty("daily") UsageCounters daily,
                @JsonProperty("monthly") UsageCounters monthly) {
            this.daily = daily == null ? new UsageCounters(0, null, 0, 0, "") : daily;
            this.monthly = monthly == null ? new UsageCounters(0, null, 0, 0, "") : monthly;
        }
    }

    /** Contains daily and monthly email usage. */
    public static final class AccountUsage {
        /** Emails contains counters for both periods. */
        @JsonProperty("emails")
        public final AccountUsageEmails emails;

        /** Construct AccountUsage from its wire fields. */
        @JsonCreator
        public AccountUsage(@JsonProperty("emails") AccountUsageEmails emails) {
            this.emails =
                    emails == null
                            ? new AccountUsageEmails(
                                    new UsageCounters(0, null, 0, 0, ""),
                                    new UsageCounters(0, null, 0, 0, ""))
                            : emails;
        }
    }

    /** Contains aggregate measures and dimensional rows. */
    public static final class EmailMetrics {
        /** StartDate is the effective beginning of the range. */
        @JsonProperty("start_date")
        public final String startDate;

        /** EndDate is the effective end of the range. */
        @JsonProperty("end_date")
        public final String endDate;

        /** Metrics lists returned measure names. */
        @JsonProperty("metrics")
        public final List<String> metrics;

        /** Dimensions lists returned groupings. */
        @JsonProperty("dimensions")
        public final List<String> dimensions;

        /** Granularity is the effective period bucket size. */
        @JsonProperty("granularity")
        public final String granularity;

        /** Totals contains measure values for the whole range. */
        @com.fasterxml.jackson.databind.annotation.JsonSerialize(
                contentUsing = MetricTotalSerializer.class)
        @JsonProperty("totals")
        public final Map<String, Double> totals;

        /** Data contains dimensional rows with provider-defined measure keys. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("data")
        public final List<Map<String, JsonNode>> data;

        /** Construct EmailMetrics from its wire fields. */
        @JsonCreator
        public EmailMetrics(
                @JsonProperty("start_date") String startDate,
                @JsonProperty("end_date") String endDate,
                @JsonProperty("metrics") List<String> metrics,
                @JsonProperty("dimensions") List<String> dimensions,
                @JsonProperty("granularity") String granularity,
                @JsonProperty("totals") Map<String, Double> totals,
                @JsonProperty("data") List<Map<String, JsonNode>> data) {
            this.startDate = startDate == null ? "" : startDate;
            this.endDate = endDate == null ? "" : endDate;
            this.metrics = metrics == null ? Collections.emptyList() : metrics;
            this.dimensions = dimensions == null ? Collections.emptyList() : dimensions;
            this.granularity = granularity == null ? "" : granularity;
            this.totals = totals == null ? Collections.emptyMap() : totals;
            this.data = data == null ? Collections.emptyList() : data;
        }
    }
}
