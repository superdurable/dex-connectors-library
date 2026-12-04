// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.nio.charset.StandardCharsets;

class PhoneNumbersTest {
    @Test
    void credentialEchoCannotEnterTheOutcome() throws Exception {
        for (String body :
                new String[] {
                    "{\"error\":\"test-token\"}",
                    "{\"data\":[],\"paging\":{\"cursors\":{\"after\":\"test-\\u0074oken\"}}}"
                }) {
            WhatsAppClient client =
                    new WhatsAppClient(
                            call -> new SecretString("test-token"),
                            "https://graph.facebook.com/v25.0",
                            request ->
                                    new ProviderHttpResponse(
                                            200,
                                            null,
                                            new ByteArrayInputStream(
                                                    body.getBytes(StandardCharsets.UTF_8)),
                                            null),
                            1024);
            Call call =
                    Call.create(
                            CallId.of("52266001-7000-4000-8000-000000000001"),
                            new ConnectionRef("whatsapp-business", "whatsapp-business"),
                            new OperationRef("whatsapp-business", "listPhoneNumbers"),
                            null,
                            1);
            QueryAttempt<PhoneNumbersPage> result =
                    client.listPhoneNumbers().invoke(call, new ListPhoneNumbersInput("123", ""));
            assertEquals("defect", result.getBranch());
            assertEquals(FailureKind.AUTHENTICATION, result.getFailure().getKind());
            assertFalse(result.getFailure().getMessage().contains("test-token"));
            assertTrue(result.getValue().numbers.isEmpty());
            assertTrue(result.getValue().nextCursor.isEmpty());
        }
    }

    @Test
    void validatesGraphTypesAndRateLimits() throws Exception {
        for (String invalid :
                new String[] {
                    "{\"data\":null}", "{\"data\":7,\"DATA\":[]}", "{\"data\":[{\"id\":\"123\"}]}"
                })
            assertThrows(
                    IOException.class,
                    () -> GraphReply.page(invalid.getBytes(StandardCharsets.UTF_8)));
        assertTrue(
                GraphReply.page("{\"DATA\":[]}".getBytes(StandardCharsets.UTF_8))
                        .numbers
                        .isEmpty());
        for (int code : new int[] {4, 17, 32, 341, 613, 80000, 80014, 130429, 131056}) {
            String body = "{\"error\":{\"code\":" + code + ",\"is_transient\":true}}";
            assertEquals(
                    FailureKind.RATE_LIMIT,
                    GraphReply.retryKind(body.getBytes(StandardCharsets.UTF_8)));
        }
    }
}
