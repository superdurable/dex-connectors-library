// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.providerhttp;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/** Incrementally reads bounded LF or CRLF provider events. Use one reader per response. */
public final class ServerSentEventReader {
    /** One complete event. */
    public static final class Event {
        /** Last event field or an empty string for the default message type. */
        public final String eventType;

        /** Data fields in arrival order, joined with line feeds. */
        public final String data;

        private Event(String eventType, String data) {
            this.eventType = eventType;
            this.data = data;
        }
    }

    /** Signals either a total-stream or a per-event size limit. */
    public static final class SizeLimitException extends IOException {
        private static final long serialVersionUID = 1L;

        /** True for total-stream exhaustion, false for the per-event or line bound. */
        public final boolean isStreamLimit;

        private SizeLimitException(boolean stream) {
            super(
                    stream
                            ? "server-sent event stream exceeds its size limit"
                            : "server-sent event exceeds its size limit");
            isStreamLimit = stream;
        }
    }

    private final BufferedInputStream body;
    private final int maxEventBytes;
    private long remainingBytes;

    /**
     * Wrap a provider response. The caller closes the body.
     *
     * @param body open provider response
     * @param maxTotalBytes byte limit including comments and line endings
     * @param maxEventBytes limit on field bytes per event and individual lines
     */
    public ServerSentEventReader(InputStream body, long maxTotalBytes, int maxEventBytes) {
        this.body = new BufferedInputStream(Objects.requireNonNull(body), 4096);
        if (maxTotalBytes < 0 || maxEventBytes < 0)
            throw new IllegalArgumentException("Negative event stream limit");
        this.remainingBytes = maxTotalBytes;
        this.maxEventBytes = maxEventBytes;
    }

    /**
     * Return the next event containing data. EOF discards an event without a closing blank line.
     *
     * @return next event or null at EOF
     * @throws IOException for transport failures or exceeded byte limits
     */
    public Event readEvent() throws IOException {
        String type = "";
        StringBuilder data = new StringBuilder();
        boolean hasData = false;
        long eventBytes = 0;
        ByteArrayOutputStream line = new ByteArrayOutputStream();
        while (readLine(line)) {
            byte[] bytes = line.toByteArray();
            int length = bytes.length;
            if (length > 0 && bytes[length - 1] == '\r') length--;
            if (length == 0) {
                if (hasData) return new Event(type, data.toString());
                type = "";
                eventBytes = 0;
                continue;
            }
            if (bytes[0] == ':') continue;
            eventBytes += length;
            if (eventBytes > maxEventBytes) throw new SizeLimitException(false);
            String field = new String(bytes, 0, length, StandardCharsets.UTF_8);
            int colon = field.indexOf(':');
            String name = colon < 0 ? field : field.substring(0, colon);
            if (!"data".equals(name) && !"event".equals(name)) continue;
            String value = colon < 0 ? "" : field.substring(colon + 1);
            if (value.startsWith(" ")) value = value.substring(1);
            if ("event".equals(name)) {
                type = value;
                continue;
            }
            if (hasData) data.append('\n');
            data.append(value);
            hasData = true;
        }
        return null;
    }

    private boolean readLine(ByteArrayOutputStream line) throws IOException {
        line.reset();
        for (int next = body.read(); next >= 0; next = body.read()) {
            if (remainingBytes == 0) throw new SizeLimitException(true);
            remainingBytes--;
            if ((long) line.size() + 1 > (long) maxEventBytes + 2)
                throw new SizeLimitException(false);
            if (next == '\n') return true;
            line.write(next);
        }
        return false;
    }
}
