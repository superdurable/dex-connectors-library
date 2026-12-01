// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.nio.charset.*;
import java.time.*;
import java.util.*;
import java.util.regex.Pattern;

final class HttpExchange {
    private static final Pattern REQUEST_ID = Pattern.compile("[A-Za-z0-9._:-]{1,128}");
    private static final byte[] REDACTED = "[REDACTED]".getBytes(StandardCharsets.US_ASCII);

    final int status;
    private final ProviderHttpHeaders headers;
    private final byte[] body;
    private final boolean truncated;

    HttpExchange(int status, ProviderHttpHeaders headers, byte[] body, boolean truncated) {
        this.status = status;
        this.headers = headers;
        this.body = body;
        this.truncated = truncated;
    }

    SendRequestOutput output(List<String> secrets) {
        String contentType = headers.first("Content-Type");
        if (contentType == null
                || contentType.length() > 256
                || contentType.chars().anyMatch(ch -> ch < ' ' || ch > '~')
                || containsSecret(contentType, secrets)) contentType = "";

        int size = truncated ? trimIncompleteUtf8(body) : body.length;
        byte[] redacted = redact(body, size, secrets);
        try {
            String text =
                    StandardCharsets.UTF_8
                            .newDecoder()
                            .decode(ByteBuffer.wrap(redacted))
                            .toString();
            return new SendRequestOutput(status, contentType, text, false, truncated);
        } catch (CharacterCodingException binary) {
            return new SendRequestOutput(
                    status,
                    contentType,
                    Base64.getEncoder().encodeToString(redacted),
                    true,
                    truncated);
        }
    }

    Receipt receipt(Call call, List<String> secrets) {
        String requestId = headers.first("X-Request-Id");
        if (requestId == null) requestId = "";
        requestId = requestId.trim();
        if (!REQUEST_ID.matcher(requestId).matches() || containsSecret(requestId, secrets))
            requestId = "";
        return receipt(call, requestId);
    }

    static Receipt receipt(Call call, String requestId) {
        return new Receipt(
                call.getId(),
                OAuth2HttpClient.PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(Instant.now()),
                call.getIdempotencyKey(),
                "",
                requestId,
                null);
    }

    Duration retryDelay() {
        return ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
    }

    static boolean isDefiniteRefusal(int status) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                return true;
            default:
                return false;
        }
    }

    static FailureKind rejectionKind(int status) {
        switch (status) {
            case 401:
                return FailureKind.AUTHENTICATION;
            case 403:
                return FailureKind.AUTHORIZATION;
            case 404:
            case 410:
                return FailureKind.NOT_FOUND;
            case 409:
                return FailureKind.CONFLICT;
            case 400:
            case 422:
                return FailureKind.VALIDATION;
            default:
                return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static boolean containsSecret(String value, List<String> secrets) {
        return secrets.stream().anyMatch(secret -> !secret.isEmpty() && value.contains(secret));
    }

    private static byte[] redact(byte[] input, int size, List<String> secrets) {
        List<byte[]> candidates = new ArrayList<>();
        for (String secret : new LinkedHashSet<>(secrets)) {
            if (!secret.isEmpty()) candidates.add(secret.getBytes(StandardCharsets.UTF_8));
        }
        candidates.sort(Comparator.comparingInt((byte[] value) -> value.length).reversed());
        ByteArrayOutputStream result = new ByteArrayOutputStream(size);
        int offset = 0;
        while (offset < size) {
            int longestMatch = 0;
            for (byte[] candidate : candidates) {
                if (matches(input, offset, size, candidate)) {
                    longestMatch = candidate.length;
                    break;
                }
            }
            if (longestMatch == 0) {
                result.write(input[offset++]);
            } else {
                result.write(REDACTED, 0, REDACTED.length);
                offset += longestMatch;
            }
        }
        return result.toByteArray();
    }

    private static boolean matches(byte[] input, int offset, int size, byte[] value) {
        if (value.length > size - offset) return false;
        for (int index = 0; index < value.length; index++) {
            if (input[offset + index] != value[index]) return false;
        }
        return true;
    }

    private static int trimIncompleteUtf8(byte[] input) {
        int size = input.length;
        for (int count = 0; size > 0 && count < 4; count++) {
            int start = size - 1;
            while (start > 0 && size - start < 4 && (input[start] & 0xc0) == 0x80) start--;
            try {
                StandardCharsets.UTF_8
                        .newDecoder()
                        .decode(ByteBuffer.wrap(input, start, size - start));
                break;
            } catch (CharacterCodingException incomplete) {
                size--;
            }
        }
        return size;
    }
}
