// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import java.time.*;
import java.time.format.DateTimeParseException;
import java.util.*;
import java.util.regex.Pattern;

final class CalendarValues {
  private static final Pattern OFFSET_TIME = Pattern.compile(
      "[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:[.,][0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})");
  private static final Pattern DATE = Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}");
  private static final Set<String> ZONES = ZoneId.getAvailableZoneIds();

  private CalendarValues() {}

  static String text(String value) {
    return value == null ? "" : value;
  }

  static <T> List<T> list(List<T> values) {
    return values == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(values));
  }

  static boolean isIdentifier(String value) {
    if (value == null || value.isEmpty()) return false;
    int first = value.codePointAt(0), last = value.codePointBefore(value.length());
    return !isWhitespace(first) && !isWhitespace(last);
  }

  private static boolean isWhitespace(int value) {
    return Character.isWhitespace(value) || Character.isSpaceChar(value) || value == 0x85;
  }

  static boolean isZone(String zone) {
    return zone.isEmpty() || "UTC".equals(zone) || ZONES.contains(zone);
  }

  static boolean isWindow(String from, String to) {
    Instant lower = instant(from), upper = instant(to);
    return lower != null && upper != null && upper.isAfter(lower)
        && Duration.between(lower, upper).compareTo(Duration.ofDays(366)) <= 0;
  }

  static Instant instant(String value) {
    if (!OFFSET_TIME.matcher(value).matches()) return null;
    int offsetStart = value.endsWith("Z") ? value.length() - 1 : value.length() - 6;
    int offsetSeconds = 0;
    if (value.charAt(offsetStart) != 'Z') {
      int hours = Integer.parseInt(value.substring(offsetStart + 1, offsetStart + 3));
      int minutes = Integer.parseInt(value.substring(offsetStart + 4));
      if (hours > 23 || minutes > 59) return null;
      offsetSeconds = (hours * 60 + minutes) * 60;
      if (value.charAt(offsetStart) == '-') offsetSeconds = -offsetSeconds;
    }
    // Go retains up to nine fractional digits.
    String local = value.substring(0, Math.min(offsetStart, 29)).replace(',', '.');
    try {
      return LocalDateTime.parse(local).toInstant(ZoneOffset.UTC).minusSeconds(offsetSeconds);
    } catch (DateTimeParseException invalid) {
      return null;
    }
  }

  static boolean isDate(String value) {
    if (!DATE.matcher(value).matches()) return false;
    try {
      LocalDate.parse(value);
      return true;
    } catch (DateTimeParseException invalid) {
      return false;
    }
  }

  static boolean isBoundary(EventDateTime value) {
    return value.date.isEmpty()
        ? instant(value.dateTime) != null
        : value.dateTime.isEmpty() && isDate(value.date);
  }

  static String firstNonempty(String value, String fallback) {
    return value.isEmpty() ? fallback : value;
  }
}
