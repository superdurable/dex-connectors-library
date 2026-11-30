// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;

import java.io.*;
import java.time.*;
import java.util.*;

final class ExportEventsOperation implements Query<ExportEventsInput, ExportedEvents> {
    private final MixpanelClient client;
    private static final String OP = "exportEvents";
    private static final ExportedEvents EMPTY = new ExportedEvents(Collections.emptyList());

    ExportEventsOperation(MixpanelClient client) {
        this.client = client;
    }

    @Override
    public QueryDefinition definition() {
        return MixpanelClient.definition(OP, QueryDefinition.class);
    }

    @Override
    public QueryAttempt<ExportedEvents> invoke(Call call, ExportEventsInput input)
            throws InterruptedException {
        try {
            if (input == null
                    || input.limit < 1
                    || input.limit > 100
                    || !validDates(input.fromDate, input.toDate))
                throw new DispatchFailure(
                        FailureKind.VALIDATION, "date range and limit must be valid");
            String url =
                    client.config.exportBaseUrl
                            + "/export?from_date="
                            + input.fromDate
                            + "&limit="
                            + input.limit
                            + "&project_id="
                            + client.config.projectId
                            + "&to_date="
                            + input.toDate;
            String body = MixpanelWire.utf8(client.send(call, OP, "GET", url, null, null));
            List<ExportedEvent> events = new ArrayList<>();
            for (String line : body.split("\n")) {
                if (MixpanelWire.blank(line)) continue;
                JsonNode row = MixpanelWire.read(line);
                String name = MixpanelWire.text(row, "event");
                if (name.isEmpty()) throw new IOException();
                JsonNode props = MixpanelWire.field(row, "properties");
                events.add(
                        new ExportedEvent(
                                name,
                                MixpanelWire.text(props, "distinct_id"),
                                MixpanelWire.integer(props, "time"),
                                MixpanelWire.text(props, "$insert_id")));
                if (events.size() > input.limit)
                    throw new DispatchFailure(
                            FailureKind.PROTOCOL, "Mixpanel returned more events than requested");
            }
            return QueryAttempt.branch("exported", new ExportedEvents(events), Receipt.empty());
        } catch (DispatchFailure error) {
            return error.query(OP, EMPTY);
        } catch (IOException malformed) {
            return new DispatchFailure(FailureKind.PROTOCOL, "Mixpanel returned invalid JSONL")
                    .query(OP, EMPTY);
        }
    }

    private static boolean validDates(String from, String to) {
        if (!from.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")
                || !to.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
        try {
            long days =
                    java.time.temporal.ChronoUnit.DAYS.between(
                            LocalDate.parse(from), LocalDate.parse(to));
            return days >= 0 && days <= 30;
        } catch (DateTimeException e) {
            return false;
        }
    }
}
