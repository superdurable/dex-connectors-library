// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;

import java.io.IOException;
import java.math.BigDecimal;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.time.temporal.ChronoField;
import java.util.Base64;
import java.util.Locale;

final class ResultValues {
    private static final DateTimeFormatter TIME =
            new DateTimeFormatterBuilder()
                    .appendPattern("HH:mm:ss")
                    .appendFraction(ChronoField.NANO_OF_SECOND, 0, 9, true)
                    .toFormatter(Locale.ROOT);

    private ResultValues() {}

    static Object decode(Column column, String value) throws IOException {
        if (value == null) return null;
        switch (column.type) {
            case "fixed":
                require(value.matches("-?[0-9]+(?:\\.[0-9]+)?"));
                return column.precision > 0 && column.precision <= 15 && column.scale == 0
                        ? Long.valueOf(value)
                        : value;
            case "real":
                switch (value.toLowerCase(Locale.ROOT)) {
                    case "nan":
                        return "NaN";
                    case "inf":
                    case "infinity":
                        return "Infinity";
                    case "-inf":
                    case "-infinity":
                        return "-Infinity";
                    default:
                        require(
                                !value.trim().isEmpty()
                                        && value.equals(value.trim())
                                        && !value.matches(".*[fFdD]$"));
                        double number = Double.parseDouble(value);
                        require(Double.isFinite(number));
                        return number;
                }
            case "decfloat":
                require(value.matches("-?[0-9]+(?:\\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"));
                return value;
            case "boolean":
                if (value.matches("1|t|T|true|TRUE|True")) return true;
                require(value.matches("0|f|F|false|FALSE|False"));
                return false;
            case "binary":
                return binary(value);
            case "date":
                require(value.matches("-?[0-9]{1,9}"));
                LocalDate date = LocalDate.ofEpochDay(Long.parseLong(value));
                return supportedYear(date.getYear()) ? date.toString() : value;
            case "time":
                return TIME.format(epoch(value).atOffset(ZoneOffset.UTC));
            case "timestamp_ntz":
                return timestamp(value, false);
            case "timestamp_ltz":
                return timestamp(value, true);
            case "timestamp_tz":
                return zoned(value);
            case "variant":
            case "object":
            case "array":
            case "map":
                JsonNode json =
                        SnowflakeClient.JSON
                                .reader()
                                .with(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                                .readTree(value);
                require(json != null && !json.isMissingNode());
                return json;
            default:
                return value;
        }
    }

    private static String binary(String value) {
        require(value.length() % 2 == 0);
        byte[] bytes = new byte[value.length() / 2];
        for (int i = 0; i < bytes.length; i++) {
            int high = hex(value.charAt(2 * i));
            int low = hex(value.charAt(2 * i + 1));
            bytes[i] = (byte) (high * 16 + low);
        }
        return Base64.getEncoder().encodeToString(bytes);
    }

    private static int hex(char value) {
        require(value < 128 && Character.digit(value, 16) >= 0);
        return Character.digit(value, 16);
    }

    private static String timestamp(String value, boolean utc) {
        LocalDateTime time = LocalDateTime.ofInstant(epoch(value), ZoneOffset.UTC);
        return supportedYear(time.getYear()) ? format(time) + (utc ? "Z" : "") : value;
    }

    private static String zoned(String value) {
        String[] parts = value.split(" ", -1);
        require(parts.length == 2 && parts[1].matches("[0-9]{1,4}"));
        int minutes = Integer.parseInt(parts[1]) - 1440;
        require(Math.abs(minutes) <= 1440);
        LocalDateTime time =
                LocalDateTime.ofInstant(epoch(parts[0]).plusSeconds(minutes * 60L), ZoneOffset.UTC);
        String offset =
                minutes == 0
                        ? "Z"
                        : String.format(
                                Locale.ROOT,
                                "%s%02d:%02d",
                                minutes < 0 ? "-" : "+",
                                Math.abs(minutes) / 60,
                                Math.abs(minutes) % 60);
        return supportedYear(time.getYear()) ? format(time) + offset : value;
    }

    private static String format(LocalDateTime time) {
        return time.toLocalDate() + "T" + TIME.format(time);
    }

    private static Instant epoch(String value) {
        require(value.matches("-?[0-9]{1,12}(?:\\.[0-9]{1,9})?"));
        BigDecimal decimal = new BigDecimal(value);
        long seconds = decimal.longValue();
        return Instant.ofEpochSecond(
                seconds,
                decimal.subtract(BigDecimal.valueOf(seconds)).movePointRight(9).longValueExact());
    }

    private static boolean supportedYear(int year) {
        return year >= 1 && year <= 9999;
    }

    private static void require(boolean valid) {
        if (!valid) throw new IllegalArgumentException("invalid Snowflake value");
    }
}
