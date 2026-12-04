// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

final class WeatherResponse {
    private WeatherResponse() {}

    static CurrentWeatherOutput weather(JsonNode wire) {
        String city = text(wire, "name");
        double temperature = temperature(wire);
        JsonNode conditions = field(wire, "weather");
        if (conditions == null || !conditions.isArray() || conditions.isEmpty())
            throw new IllegalArgumentException("Missing weather conditions");
        String first = "";
        for (int i = 0; i < conditions.size(); i++) {
            String description = text(conditions.get(i), "description");
            if (i == 0) first = description;
        }
        return new CurrentWeatherOutput(city, temperature, first);
    }

    static ForecastOutput forecast(JsonNode wire) {
        JsonNode city = field(wire, "city");
        String name = city == null ? "" : text(city, "name");
        JsonNode list = field(wire, "list");
        if (list == null || !list.isArray())
            throw new IllegalArgumentException("Missing forecast points");
        List<ForecastEntry> entries = new ArrayList<>();
        for (JsonNode point : list) {
            long timestamp = integer(point, "dt");
            if (timestamp <= 0) throw new IllegalArgumentException("Invalid forecast timestamp");
            entries.add(new ForecastEntry(timestamp, temperature(point)));
        }
        return new ForecastOutput(name, entries);
    }

    private static double temperature(JsonNode wire) {
        JsonNode value = field(field(wire, "main"), "temp");
        if (value == null || !value.isNumber() || !Double.isFinite(value.doubleValue()))
            throw new IllegalArgumentException("Missing or invalid temperature");
        return value.doubleValue();
    }

    private static long integer(JsonNode record, String key) {
        JsonNode node = field(record, key);
        if (node == null || node.isNull()) return 0;
        if (!node.isIntegralNumber() || !node.canConvertToLong())
            throw new IllegalArgumentException("Invalid OpenWeatherMap integer");
        return node.longValue();
    }

    private static String text(JsonNode record, String key) {
        JsonNode node = field(record, key);
        if (node == null || node.isNull()) return "";
        if (!node.isTextual()) throw new IllegalArgumentException("Invalid OpenWeatherMap text");
        return node.textValue();
    }

    private static JsonNode field(JsonNode record, String key) {
        if (record != null && record.isNull()) return null;
        if (record == null || !record.isObject())
            throw new IllegalArgumentException("Invalid OpenWeatherMap record");
        JsonNode found = null;
        Iterator<Map.Entry<String, JsonNode>> fields = record.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (field.getKey().equalsIgnoreCase(key)) found = field.getValue();
        }
        return found;
    }
}
