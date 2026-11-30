// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import java.net.InetAddress;
import java.net.UnknownHostException;

final class EnrollmentAddress {
    private EnrollmentAddress() {}

    static boolean isValid(String address) {
        int at = address.indexOf('@');
        if (at < 1 || at != address.lastIndexOf('@') || !atom(address.substring(0, at)))
            return false;
        String domain = address.substring(at + 1);
        if (!domain.startsWith("[") || !domain.endsWith("]")) return atom(domain);
        String literal = domain.substring(1, domain.length() - 1);
        if (literal.indexOf(':') < 0) return ipv4(literal);
        if (!literal.matches("[0-9a-fA-F:.]+")) return false;
        if (literal.contains(".") && !ipv4(literal.substring(literal.lastIndexOf(':') + 1)))
            return false;
        try {
            InetAddress.getByName(literal);
            return true;
        } catch (UnknownHostException invalid) {
            return false;
        }
    }

    private static boolean ipv4(String value) {
        String[] octets = value.split("\\.", -1);
        if (octets.length != 4) return false;
        for (String octet : octets)
            if (!octet.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(octet) > 255) return false;
        return true;
    }

    private static boolean atom(String value) {
        if (value.isEmpty() || value.startsWith(".") || value.endsWith(".") || value.contains(".."))
            return false;
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            if (c <= 32 || c == 127 || "()<>[]:;@,\\\"".indexOf(c) >= 0) return false;
        }
        return true;
    }
}
