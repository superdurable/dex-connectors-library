// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

final class TicketFilters {
    private static final Pattern TAG =
            Pattern.compile("[A-Za-z0-9](?:[A-Za-z0-9 _./+-]{0,62}[A-Za-z0-9_./+-])?");
    private static final Pattern DATE = Pattern.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}");
    private static final String ATOM_EXCLUDED = "()<>[]:;@\\,\"";

    private TicketFilters() {}

    static String query(SearchTicketsInput input) {
        List<String> groups = new ArrayList<>();
        appendNumbers(groups, "status", input.statuses, 2, Long.MAX_VALUE);
        appendNumbers(groups, "priority", input.priorities, 1, 4);
        if (!validTags(input.tags)) throw invalid();
        List<String> tags = new ArrayList<>();
        for (String tag : input.tags) tags.add("tag:'" + tag + "'");
        appendGroup(groups, tags);
        String date = input.updatedSinceDate;
        if (!date.isEmpty()) {
            if (!DATE.matcher(date).matches() || !date.equals(LocalDate.parse(date).toString()))
                throw invalid();
            groups.add("updated_at:>'" + date + "'");
        }
        String filter = String.join(" AND ", groups);
        if (filter.isEmpty() || filter.length() + 2 > 512) throw invalid();
        return filter;
    }

    static boolean validTags(List<String> tags) {
        Set<String> seen = new HashSet<>();
        for (String tag : tags) {
            if (tag == null
                    || !TAG.matcher(tag).matches()
                    || !seen.add(tag.toLowerCase(Locale.ROOT))) return false;
        }
        return true;
    }

    private static void appendNumbers(
            List<String> groups, String name, List<Long> values, long min, long max) {
        Set<Long> seen = new HashSet<>();
        List<String> terms = new ArrayList<>();
        for (Long value : values) {
            if (value == null || value < min || value > max || !seen.add(value)) throw invalid();
            terms.add(name + ":" + value);
        }
        appendGroup(groups, terms);
    }

    private static void appendGroup(List<String> groups, List<String> terms) {
        if (terms.size() == 1) groups.add(terms.get(0));
        if (terms.size() > 1) groups.add("(" + String.join(" OR ", terms) + ")");
    }

    static boolean validEmail(String value) {
        if (value.codePoints()
                .anyMatch(c -> " \"'()<>,;".indexOf(c) >= 0 || (c >= 0xd800 && c <= 0xdfff)))
            return false;
        int separator = value.indexOf('@');
        if (separator < 1
                || separator != value.lastIndexOf('@')
                || !dotAtom(value.substring(0, separator))) return false;
        String domain = value.substring(separator + 1);
        if (domain.startsWith("[") && domain.endsWith("]"))
            return literal(domain.substring(1, domain.length() - 1));
        return dotAtom(domain);
    }

    private static boolean dotAtom(String value) {
        return !value.isEmpty()
                && !value.startsWith(".")
                && !value.endsWith(".")
                && !value.contains("..")
                && value.codePoints()
                        .allMatch(
                                c ->
                                        c >= 0x80
                                                || (c >= 0x21
                                                        && c <= 0x7e
                                                        && ATOM_EXCLUDED.indexOf(c) < 0));
    }

    private static boolean literal(String value) {
        if (value.indexOf(':') >= 0 && value.matches("[0-9A-Fa-f:.]+")) {
            try {
                InetAddress.getByName(value);
                return true;
            } catch (UnknownHostException invalid) {
                return false;
            }
        }
        String[] parts = value.split("\\.", -1);
        if (parts.length != 4) return false;
        for (String part : parts)
            if (!part.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(part) > 255) return false;
        return true;
    }

    static boolean equalFold(String first, String second) {
        int[] left = first.codePoints().toArray();
        int[] right = second.codePoints().toArray();
        if (left.length != right.length) return false;
        for (int index = 0; index < left.length; index++)
            if (fold(left[index]) != fold(right[index])) return false;
        return true;
    }

    private static int fold(int scalar) {
        if (scalar == 0x130 || scalar == 0x131) return scalar;
        return Character.toLowerCase(Character.toUpperCase(scalar));
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("Invalid Freshdesk ticket filter");
    }
}
