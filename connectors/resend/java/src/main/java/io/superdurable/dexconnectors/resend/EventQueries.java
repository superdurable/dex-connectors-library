// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.EventModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class EventQueries {
    private EventQueries() {}

    private static Event decodeEvent(JsonNode fields) {
        return new Event(
                text(field(fields, "id")),
                text(field(fields, "name")),
                eventSchema(field(fields, "schema")),
                text(field(fields, "created_at")),
                text(field(fields, "updated_at")));
    }

    private static EventPage decodeEventPage(JsonNode fields) {
        return new EventPage(
                records(field(fields, "data"), true, row -> decodeEvent(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetEventInput, Event> getEvent(ResendClient client) {
        return client.resourceQuery(
                "getEvent",
                "found",
                new Event("", "", null, "", ""),
                EventQueries::route,
                fields -> {
                    Event item = decodeEvent(fields);
                    if (item.id.isEmpty())
                        throw new IllegalArgumentException("Missing Resend identifier");
                    return item;
                });
    }

    static Query<ListEventsInput, EventPage> listEvents(ResendClient client) {
        return client.resourceQuery(
                "listEvents",
                "listed",
                new EventPage(Collections.emptyList(), false),
                EventQueries::route,
                EventQueries::decodeEventPage);
    }

    private static String route(GetEventInput input) {
        if (input == null || isBlank(input.identifier)) return null;
        return "/events/" + encodedSegment(input.identifier);
    }

    private static String route(ListEventsInput input) {
        if (input == null) return null;
        String query = pageQuery(input.limit, input.after, false);
        return query == null ? null : "/events" + query;
    }

    private static Map<String, String> eventSchema(JsonNode value) {
        if (value == null || value.isNull()) return null;
        if (!value.isObject()) throw new IllegalArgumentException("Invalid event schema");
        Map<String, String> schema = new LinkedHashMap<>();
        value.fields()
                .forEachRemaining(entry -> schema.put(entry.getKey(), text(entry.getValue())));
        return schema;
    }
}
