// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.ContactPropertyModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class ContactPropertyQueries {
    private ContactPropertyQueries() {}

    private static ContactProperty decodeContactProperty(JsonNode fields) {
        return new ContactProperty(
                text(field(fields, "id")),
                text(field(fields, "key")),
                text(field(fields, "type")),
                propertyFallback(field(fields, "fallback_value")));
    }

    private static ContactPropertyPage decodeContactPropertyPage(JsonNode fields) {
        return new ContactPropertyPage(
                records(field(fields, "data"), true, row -> decodeContactProperty(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetContactPropertyInput, ContactProperty> getContactProperty(ResendClient client) {
        return client.resourceQuery(
                "getContactProperty",
                "found",
                new ContactProperty("", "", "", null),
                ContactPropertyQueries::route,
                fields -> {
                    ContactProperty item = decodeContactProperty(fields);
                    if (item.id.isEmpty() || item.key.isEmpty() || item.type.isEmpty())
                        throw new IllegalArgumentException("Missing Resend identifier");
                    return item;
                });
    }

    static Query<ListContactPropertiesInput, ContactPropertyPage> listContactProperties(
            ResendClient client) {
        return client.resourceQuery(
                "listContactProperties",
                "listed",
                new ContactPropertyPage(Collections.emptyList(), false),
                ContactPropertyQueries::route,
                ContactPropertyQueries::decodeContactPropertyPage);
    }

    private static String route(GetContactPropertyInput input) {
        if (input == null || isBlank(input.id)) return null;
        return "/contact-properties/" + encodedSegment(input.id);
    }

    private static String route(ListContactPropertiesInput input) {
        if (input == null) return null;
        String query = pageQuery(input.limit, input.after, false);
        return query == null ? null : "/contact-properties" + query;
    }

    private static JsonNode propertyFallback(JsonNode value) {
        if (value == null || value.isNull())
            return com.fasterxml.jackson.databind.node.NullNode.getInstance();
        com.fasterxml.jackson.databind.node.JsonNodeFactory json =
                com.fasterxml.jackson.databind.node.JsonNodeFactory.instance;
        if (value.isObject()) {
            com.fasterxml.jackson.databind.node.ObjectNode result = json.objectNode();
            value.fields()
                    .forEachRemaining(entry ->
                            result.set(entry.getKey(), propertyFallback(entry.getValue())));
            return result;
        }
        if (value.isArray()) {
            com.fasterxml.jackson.databind.node.ArrayNode result = json.arrayNode();
            value.forEach(item -> result.add(propertyFallback(item)));
            return result;
        }
        if (!value.isNumber()) return value;
        double number = value.doubleValue();
        if (!Double.isFinite(number)) throw new IllegalArgumentException("Invalid fallback number");
        if (Math.rint(number) == number && Math.abs(number) < 1e21)
            return json.numberNode(java.math.BigDecimal.valueOf(number).toBigIntegerExact());
        return json.numberNode(number);
    }
}
