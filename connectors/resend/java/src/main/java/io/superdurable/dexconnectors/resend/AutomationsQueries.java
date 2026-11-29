// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.AutomationsModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class AutomationsQueries {
    private AutomationsQueries() {}

    private static Automation decodeAutomation(JsonNode fields) {
        return new Automation(
                text(field(fields, "id")),
                text(field(fields, "name")),
                text(field(fields, "status")),
                text(field(fields, "created_at")),
                text(field(fields, "updated_at")));
    }

    private static AutomationPage decodeAutomationPage(JsonNode fields) {
        return new AutomationPage(
                records(field(fields, "data"), true, row -> decodeAutomation(object(row))),
                flag(fields, "has_more"));
    }

    private static AutomationRun decodeAutomationRun(JsonNode fields) {
        return new AutomationRun(
                text(field(fields, "id")),
                text(field(fields, "status")),
                text(field(fields, "started_at")),
                text(field(fields, "completed_at")),
                text(field(fields, "created_at")));
    }

    private static AutomationRunPage decodeAutomationRunPage(JsonNode fields) {
        return new AutomationRunPage(
                records(field(fields, "data"), true, row -> decodeAutomationRun(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetAutomationInput, Automation> getAutomation(ResendClient client) {
        return client.resourceQuery(
                "getAutomation",
                "found",
                new Automation("", "", "", "", ""),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/automations/" + encodedSegment(input.id);
                },
                fields -> {
                    Automation value = decodeAutomation(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListAutomationsInput, AutomationPage> listAutomations(ResendClient client) {
        return client.resourceQuery(
                "listAutomations",
                "listed",
                new AutomationPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    if (!input.status.isEmpty()
                            && !Arrays.asList("enabled", "disabled").contains(input.status))
                        return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    if (!input.status.isEmpty())
                        query +=
                                (query.isEmpty() ? "?" : "&")
                                        + "status="
                                        + escape(input.status, true);
                    return "/automations" + query;
                },
                AutomationsQueries::decodeAutomationPage);
    }

    static Query<GetAutomationRunInput, AutomationRun> getAutomationRun(ResendClient client) {
        return client.resourceQuery(
                "getAutomationRun",
                "found",
                new AutomationRun("", "", "", "", ""),
                input -> {
                    if (input == null || isBlank(input.automationId) || isBlank(input.runId))
                        return null;
                    return "/automations/"
                            + encodedSegment(input.automationId)
                            + "/runs/"
                            + encodedSegment(input.runId);
                },
                fields -> {
                    AutomationRun value = decodeAutomationRun(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListAutomationRunsInput, AutomationRunPage> listAutomationRuns(
            ResendClient client) {
        return client.resourceQuery(
                "listAutomationRuns",
                "listed",
                new AutomationRunPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.automationId)) return null;
                    if (!input.status.isEmpty()) {
                        for (String value : input.status.split(",", -1))
                            if (!Arrays.asList("running", "completed", "failed", "cancelled")
                                    .contains(value)) return null;
                    }
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    if (!input.status.isEmpty())
                        query +=
                                (query.isEmpty() ? "?" : "&")
                                        + "status="
                                        + escape(input.status, true);
                    return "/automations/" + encodedSegment(input.automationId) + "/runs" + query;
                },
                AutomationsQueries::decodeAutomationRunPage);
    }
}
