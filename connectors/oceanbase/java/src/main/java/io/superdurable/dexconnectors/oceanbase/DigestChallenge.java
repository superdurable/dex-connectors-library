// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.regex.Pattern;

final class DigestChallenge {
    private static final Pattern EDGES = Pattern.compile("(?U)^\\s+|\\s+$");
    private final String realm, nonce, opaque, algorithm;

    private DigestChallenge(Map<String, String> parameters) {
        realm = parameters.get("realm");
        nonce = parameters.get("nonce");
        opaque = parameters.get("opaque");
        algorithm = parameters.getOrDefault("algorithm", "MD5");
    }

    static DigestChallenge parse(String header) {
        if (header == null
                || size(header) > 8192
                || !header.regionMatches(true, 0, "Digest ", 0, 7)) return null;
        Map<String, String> params = new HashMap<>();
        String rest = trim(header.substring(7));
        while (!rest.isEmpty()) {
            int pos = rest.indexOf('=');
            if (pos < 1) return null;
            String name = trim(rest.substring(0, pos)).toLowerCase(Locale.ROOT);
            if (name.isEmpty() || params.containsKey(name)) return null;
            rest = trim(rest.substring(pos + 1));
            String value;
            if (rest.startsWith("\"")) {
                StringBuilder b = new StringBuilder();
                int index = 1;
                while (index < rest.length() && rest.charAt(index) != '"') {
                    char c = rest.charAt(index++);
                    if (c == '\\') {
                        if (index == rest.length()) return null;
                        c = rest.charAt(index++);
                    }
                    b.append(c);
                }
                if (index == rest.length()) return null;
                value = b.toString();
                rest = trim(rest.substring(index + 1));
            } else {
                int end = rest.indexOf(',');
                if (end < 0) end = rest.length();
                value = trim(rest.substring(0, end));
                rest = rest.substring(end);
            }
            if (value.isEmpty()
                    || size(value) > 2048
                    || value.chars().anyMatch(c -> c < 32 || c == 127)) return null;
            params.put(name, value);
            if (!rest.isEmpty()) {
                if (!rest.startsWith(",")) return null;
                rest = trim(rest.substring(1));
                if (rest.isEmpty()) return null;
            }
        }
        DigestChallenge challenge = new DigestChallenge(params);
        if (challenge.realm == null
                || challenge.nonce == null
                || "true".equalsIgnoreCase(params.get("stale"))
                || !Arrays.asList("MD5", "MD5-SESS", "SHA-256", "SHA-256-SESS")
                        .contains(challenge.algorithm.toUpperCase(Locale.ROOT))) return null;
        return Arrays.stream(params.getOrDefault("qop", "").split(","))
                        .anyMatch(q -> trim(q).equals("auth"))
                ? challenge
                : null;
    }

    String authorization(String user, String password, String uri, byte[] bytes) {
        String cnonce = hex(bytes);
        String ha1 = hash(user + ":" + realm + ":" + password);
        if (algorithm.toUpperCase(Locale.ROOT).endsWith("-SESS"))
            ha1 = hash(ha1 + ":" + nonce + ":" + cnonce);
        String response =
                hash(ha1 + ":" + nonce + ":00000001:" + cnonce + ":auth:" + hash("GET:" + uri));
        return "Digest username="
                + quote(user)
                + ", realm="
                + quote(realm)
                + ", nonce="
                + quote(nonce)
                + ", uri="
                + quote(uri)
                + ", response="
                + quote(response)
                + ", algorithm="
                + algorithm
                + ", qop=auth, nc=00000001, cnonce="
                + quote(cnonce)
                + (opaque == null ? "" : ", opaque=" + quote(opaque));
    }

    private String hash(String text) {
        try {
            return hex(
                    MessageDigest.getInstance(
                                    algorithm.toUpperCase(Locale.ROOT).startsWith("SHA-256")
                                            ? "SHA-256"
                                            : "MD5")
                            .digest(text.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("Digest algorithm unavailable", unavailable);
        }
    }

    private static String hex(byte[] bytes) {
        StringBuilder b = new StringBuilder(bytes.length * 2);
        for (byte v : bytes) {
            b.append(Character.forDigit((v & 255) >>> 4, 16));
            b.append(Character.forDigit(v & 15, 16));
        }
        return b.toString();
    }

    private static String quote(String s) {
        return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
    }

    private static int size(String s) {
        return s.getBytes(StandardCharsets.UTF_8).length;
    }

    private static String trim(String s) {
        return EDGES.matcher(s).replaceAll("");
    }
}
