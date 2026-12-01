// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.concurrent.*;
import java.util.concurrent.locks.ReentrantLock;

final class WeComTokenCache {
    private final ConcurrentMap<String, Slot> slots = new ConcurrentHashMap<>();

    Slot slot(WeComCredentials material) {
        String key =
                material.corpId
                        + ":"
                        + GoCompatibleJson.sha256Hex(
                                material.corpSecret.reveal().getBytes(StandardCharsets.UTF_8));
        return slots.computeIfAbsent(key, ignored -> new Slot());
    }

    static final class TokenFailure extends Exception {
        final FailureKind kind;
        final boolean retry;

        TokenFailure(FailureKind kind, boolean retry) {
            super("WeCom token exchange failed");
            this.kind = kind;
            this.retry = retry;
        }
    }

    static final class Slot {
        private final ReentrantLock lock = new ReentrantLock();
        private String value = "";
        private Instant expiry = Instant.MIN;

        String resolve(WeComClient client, WeComCredentials material)
                throws TokenFailure, InterruptedException {
            lock.lockInterruptibly();
            try {
                if (!value.isEmpty() && Instant.now().isBefore(expiry)) return value;
                try (ProviderHttpResponse response = client.send(client.tokenRequest(material))) {
                    int status = response.getStatusCode();
                    if (status != 200) {
                        if (WeComReply.definiteRefusal(status))
                            throw new TokenFailure(FailureKind.PROVIDER_REJECTION, false);
                        throw new TokenFailure(
                                status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                                true);
                    }
                    byte[] bytes = response.readBoundedBody(client.byteLimit());
                    try {
                        return accept(bytes);
                    } catch (IOException malformed) {
                        throw new TokenFailure(FailureKind.PROTOCOL, true);
                    }
                } catch (BodyTooLargeException oversized) {
                    throw new TokenFailure(FailureKind.RESPONSE_TOO_LARGE, true);
                } catch (IOException | AddressRefusalException unavailable) {
                    throw new TokenFailure(FailureKind.TRANSPORT, true);
                }
            } finally {
                lock.unlock();
            }
        }

        private String accept(byte[] bytes) throws IOException, TokenFailure {
            long code = WeComReply.parse(bytes, false).code;
            long seconds = 0;
            String token = "";
            try (JsonParser parser =
                    WeComClient.JSON.createParser(new String(bytes, StandardCharsets.UTF_8))) {
                parser.nextToken();
                while (parser.nextToken() == JsonToken.FIELD_NAME) {
                    String name = parser.currentName();
                    JsonToken type = parser.nextToken();
                    if (type == JsonToken.VALUE_NULL) continue;
                    if (name.equalsIgnoreCase("access_token")) {
                        if (type != JsonToken.VALUE_STRING)
                            throw new IOException("Invalid token response");
                        token = parser.getText();
                    } else if (name.equalsIgnoreCase("expires_in")) {
                        if (type != JsonToken.VALUE_NUMBER_INT)
                            throw new IOException("Invalid token expiry");
                        seconds = parser.getLongValue();
                    } else parser.skipChildren();
                }
            }
            if (code != 0)
                throw new TokenFailure(
                        WeComReply.failureKind(code), code == -1 || code == 45009 || code == 45033);
            if (token.length() > 512
                    || !ProviderHttp.isHeaderSafeCredential(token)
                    || seconds <= 0
                    || seconds > Long.MAX_VALUE / 1_000_000_000L)
                throw new TokenFailure(FailureKind.PROTOCOL, true);
            Duration lifetime = Duration.ofSeconds(seconds);
            expiry =
                    Instant.now()
                            .plus(seconds > 600 ? lifetime.minusMinutes(5) : lifetime.dividedBy(2));
            value = token;
            return value;
        }

        void invalidate(String rejected) throws InterruptedException {
            lock.lockInterruptibly();
            try {
                if (value.equals(rejected)) {
                    value = "";
                    expiry = Instant.MIN;
                }
            } finally {
                lock.unlock();
            }
        }
    }
}
