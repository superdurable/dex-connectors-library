// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

class WhatsAppStepAttempts {
    final CallId id = CallId.of(UUID.randomUUID().toString());
    JsonNode checkpoint;
    int number;
    Instant firstAttemptAt = Instant.now();

    Call next(String operation, String connection, int maxSends) {
        number++;
        Context context =
                (Context)
                        java.lang.reflect.Proxy.newProxyInstance(
                                Context.class.getClassLoader(),
                                new Class<?>[] {Context.class},
                                (proxy, method, arguments) -> {
                                    switch (method.getName()) {
                                        case "hashCode":
                                            return System.identityHashCode(proxy);
                                        case "equals":
                                            return proxy == arguments[0];
                                        case "getFirstAttemptAt":
                                            return firstAttemptAt;
                                        case "getAttempt":
                                            return number;
                                        case "getAttemptDeadline":
                                            return Instant.now().plusSeconds(30);
                                        case "getTimeStamp":
                                            return Instant.now();
                                        case "isCancellationRequested":
                                            return false;
                                        case "hasLastHeartbeatValue":
                                            return checkpoint != null;
                                        case "getLastHeartbeatValue":
                                            return WhatsAppClient.JSON.convertValue(
                                                    checkpoint, (Class<?>) arguments[0]);
                                        case "recordHeartbeat":
                                            checkpoint =
                                                    WhatsAppClient.JSON.valueToTree(arguments[0]);
                                            return null;
                                        default:
                                            throw new UnsupportedOperationException(
                                                    method.getName());
                                    }
                                });
        return Call.create(
                id,
                new ConnectionRef("whatsapp-business", connection),
                new OperationRef("whatsapp-business", operation),
                context,
                maxSends);
    }
}
