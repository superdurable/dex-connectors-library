// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.databind.JsonNode;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.util.*;

final class AppResponses {
    private AppResponses() {}

    static JsonNode field(JsonNode obj, String name) {
        if (obj == null || !obj.isObject())
            throw new IllegalArgumentException("Missing response object");
        JsonNode found = null;
        Iterator<Map.Entry<String, JsonNode>> fields = obj.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(name)) found = entry.getValue();
        }
        return found;
    }

    private static String text(JsonNode field) {
        if (field == null || field.isNull()) return "";
        if (!field.isTextual()) throw new IllegalArgumentException("Invalid text field");
        return field.textValue();
    }

    private static long number(JsonNode value) {
        if (value == null || value.isNull()) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid count or ID");
        return value.longValue();
    }

    private static JsonNode array(JsonNode value) {
        if (value == null || !value.isArray())
            throw new IllegalArgumentException("Missing response list");
        return value;
    }

    static CustomerLookupPage customers(JsonNode page, String email) {
        List<String> ids = new ArrayList<>();
        for (JsonNode row : array(field(page, "results"))) {
            String id = text(field(row, "cio_id"));
            if (id.isEmpty()) throw new IllegalArgumentException("Missing customer ID");
            ids.add(id);
        }
        return new CustomerLookupPage(email, ids);
    }

    static CampaignSummary campaign(JsonNode row) {
        long id = number(field(row, "id"));
        String name = text(field(row, "name"));
        JsonNode active = field(row, "active");
        if (id == 0
                || name.codePoints()
                        .allMatch(c -> Character.isSpaceChar(c) || (c >= 9 && c <= 13) || c == 0x85)
                || (active != null && !active.isNull() && !active.isBoolean()))
            throw new IllegalArgumentException("Invalid campaign");
        return new CampaignSummary(
                id, name, active != null && active.booleanValue(), text(field(row, "state")));
    }

    static CampaignsPage campaigns(JsonNode page) {
        List<CampaignSummary> items = new ArrayList<>();
        for (JsonNode row : array(field(page, "campaigns"))) items.add(campaign(row));
        return new CampaignsPage(items);
    }

    static CampaignMetrics metrics(JsonNode page, long id) {
        JsonNode series = field(field(page, "metric"), "series");
        if (series == null || !series.isObject())
            throw new IllegalArgumentException("Missing campaign metrics");
        Map<String, List<Long>> result = new LinkedHashMap<>();
        series.fields()
                .forEachRemaining(
                        entry -> {
                            if (entry.getKey().isEmpty())
                                throw new IllegalArgumentException("Missing metric name");
                            List<Long> counts = new ArrayList<>();
                            for (JsonNode value : array(entry.getValue()))
                                counts.add(number(value));
                            result.put(entry.getKey(), counts);
                        });
        return new CampaignMetrics(id, result);
    }

    static boolean validEmail(String value) {
        if (value == null
                || value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 320
                || !value.equals(value.trim())) return false;
        int at = value.indexOf('@');
        if (at <= 0 || !dotAtom(value.substring(0, at))) return false;
        String domain = value.substring(at + 1);
        if (dotAtom(domain)) return true;
        if (!domain.startsWith("[") || !domain.endsWith("]")) return false;
        String literal = domain.substring(1, domain.length() - 1);
        if (literal.contains(":") && literal.matches("[0-9a-fA-F:.]+")) {
            try {
                InetAddress.getByName(literal);
                return true;
            } catch (UnknownHostException invalid) {
                return false;
            }
        }
        String[] octets = literal.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets)
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        return true;
    }

    private static boolean dotAtom(String part) {
        if (part.isEmpty() || part.startsWith(".") || part.endsWith(".") || part.contains(".."))
            return false;
        return part.codePoints()
                .allMatch(
                        c ->
                                c >= 128
                                        || Character.isLetterOrDigit(c)
                                        || ".!#$%&'*+/=?^_`{|}~-".indexOf(c) >= 0);
    }
}
