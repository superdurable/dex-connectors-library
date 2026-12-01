// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

final class WeComReply {
    final int status;
    final Duration delay;
    final byte[] body;
    final FailureKind bodyFailure;

    private WeComReply(int status, Duration delay, byte[] body, FailureKind bodyFailure) {
        this.status = status;
        this.delay = delay;
        this.body = body;
        this.bodyFailure = bodyFailure;
    }

    static WeComReply read(ProviderHttpResponse response, long limit) {
        int status = response.getStatusCode();
        Duration after = WeComClient.retryDelay(response);
        if (!success(status) && !definiteRefusal(status))
            return new WeComReply(status, after, null, null);
        try {
            return new WeComReply(status, after, response.readBoundedBody(limit), null);
        } catch (BodyTooLargeException error) {
            return new WeComReply(status, after, null, FailureKind.RESPONSE_TOO_LARGE);
        } catch (IOException error) {
            return new WeComReply(status, after, null, FailureKind.TRANSPORT);
        }
    }

    static boolean success(int status) {
        return status >= 200 && status < 300;
    }

    static boolean definiteRefusal(int status) {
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

    boolean readableRefusal() {
        if (bodyFailure != null) return false;
        try {
            Envelope result = parse(body, true);
            return (result.code == null || result.code != 0) && result.messageId.isEmpty();
        } catch (IOException malformed) {
            return true;
        }
    }

    static final class Envelope {
        Long code;
        String messageId = "";
    }

    static Envelope parse(byte[] bytes, boolean refusal) throws IOException {
        Envelope result = new Envelope();
        try (JsonParser parser =
                WeComClient.JSON.createParser(new String(bytes, StandardCharsets.UTF_8))) {
            if (parser.nextToken() != JsonToken.START_OBJECT)
                throw new IOException("Invalid WeCom envelope");
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                JsonToken token = parser.nextToken();
                if (name.equalsIgnoreCase("errcode")) {
                    if (token == JsonToken.VALUE_NULL) result.code = null;
                    else if (token == JsonToken.VALUE_NUMBER_INT)
                        result.code = parser.getLongValue();
                    else throw new IOException("Invalid WeCom response code");
                } else if (refusal && name.equalsIgnoreCase("msgid")
                        || !refusal && name.equalsIgnoreCase("errmsg")) {
                    if (token == JsonToken.VALUE_STRING) {
                        if (refusal) result.messageId = parser.getText();
                    } else if (token != JsonToken.VALUE_NULL)
                        throw new IOException("Invalid WeCom response field");
                } else parser.skipChildren();
            }
            if (parser.currentToken() != JsonToken.END_OBJECT
                    || parser.nextToken() != null
                    || !refusal && result.code == null)
                throw new IOException("Invalid WeCom response");
        }
        return result;
    }

    static FailureKind failureKind(long code) {
        if (code == -1) return FailureKind.AVAILABILITY;
        if (code == 45009 || code == 45033) return FailureKind.RATE_LIMIT;
        if (code == 40001 || code == 40013 || code == 40014 || code == 41001 || code == 42001)
            return FailureKind.AUTHENTICATION;
        if (code == 60020 || code == 48002 || code == 301002) return FailureKind.AUTHORIZATION;
        return FailureKind.PROVIDER_REJECTION;
    }
}
