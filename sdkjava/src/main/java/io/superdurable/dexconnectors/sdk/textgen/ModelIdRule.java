// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

/** Selects validation according to how the model identifier reaches the provider. */
public enum ModelIdRule {
    /** Opaque body value of up to 256 printable ASCII characters without spaces. */
    BODY,
    /** A single URL path component with an optional models/ prefix. */
    PATH_SEGMENT;

    /**
     * Prefer a nonblank request override and return the canonical provider ID. Errors omit input
     * values.
     *
     * @param requestModel optional model override
     * @param connectionModel configured fallback model
     * @return canonical identifier accepted by the provider
     */
    public String resolve(String requestModel, String connectionModel) {
        String model = trimWhitespace(requestModel);
        if (model.isEmpty()) model = trimWhitespace(connectionModel);
        if (this == BODY) {
            if (!model.matches("[!-~]{1,256}"))
                throw new IllegalArgumentException(
                        "model ID must be 1 to 256 printable ASCII characters without spaces");
            return model;
        }
        String segment = model.startsWith("models/") ? model.substring(7) : model;
        if (!segment.matches("[A-Za-z0-9][A-Za-z0-9._-]{0,127}"))
            throw new IllegalArgumentException(
                    "model ID must start with a letter or digit and contain at most 128 letters,"
                            + " digits, '.', '_', or '-'");
        return segment;
    }

    static String trimWhitespace(String value) {
        if (value == null) return "";
        int start = 0, end = value.length();
        while (start < end && isSpace(value.charAt(start))) start++;
        while (end > start && isSpace(value.charAt(end - 1))) end--;
        return value.substring(start, end);
    }

    private static boolean isSpace(char ch) {
        return ch >= 9 && ch <= 13 || ch == 0x85 || Character.isSpaceChar(ch);
    }
}
