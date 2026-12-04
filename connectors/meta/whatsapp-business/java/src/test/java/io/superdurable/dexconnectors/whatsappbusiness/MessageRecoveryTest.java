// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.time.*;
import java.util.*;

class MessageRecoveryTest {
    static final SendTextMessageInput TEXT = new SendTextMessageInput("123", "123456", "部署完成");

    static final class Attempt extends WhatsAppStepAttempts {
        int requests;
        CredentialProvider<SecretString> credentials =
                call -> new SecretString("test-access-token");
        ProviderHttpTransport transport;

        MutationAttempt<SentMessage> invoke(int maxSends) throws Exception {
            WhatsAppClient client =
                    new WhatsAppClient(
                            credentials,
                            "https://graph.facebook.com/v25.0",
                            req -> {
                                requests++;
                                return transport.send(req);
                            },
                            512);
            return client.sendTextMessage()
                    .invoke(next("sendTextMessage", "whatsapp-business", maxSends), TEXT);
        }

        void respond(int status, String body) {
            transport =
                    request ->
                            ProviderHttpResponse.buffered(
                                    status,
                                    null,
                                    body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        }
    }

    @Test
    void confirmsAcceptedPostFromCheckpoint() throws Exception {
        Attempt attempt = new Attempt();
        attempt.respond(
                200,
                "{\"messages\":[{\"id\":\"wamid.accepted\"}],\"messaging_product\":\"whatsapp\"}");
        assertEquals("sent", attempt.invoke(3).getBranch());
        attempt.credentials =
                call -> {
                    throw new AssertionError("accepted marker must finish without credentials");
                };
        SentMessage restored = attempt.invoke(3).getValue();
        assertEquals("wamid.accepted", restored.messageId);
        assertEquals(1, attempt.requests);
    }

    @Test
    void brokenSuccessIsImmediatelyUncertain() throws Exception {
        Attempt attempt = new Attempt();
        attempt.transport =
                request ->
                        new ProviderHttpResponse(
                                200,
                                null,
                                new InputStream() {
                                    public int read() throws IOException {
                                        throw new IOException("test-access-token");
                                    }
                                },
                                null);
        MutationAttempt<?> result = attempt.invoke(3);
        assertEquals("uncertain", result.getBranch());
        assertEquals(FailureKind.TRANSPORT, result.getFailure().getKind());
        assertFalse(result.getFailure().getMessage().contains("test-access-token"));
    }

    @Test
    void preservesPriorSendThroughUnavailableCredentialsAndRefusal() throws Exception {
        Attempt attempt = new Attempt();
        attempt.respond(500, "");
        assertEquals(MutationAttempt.Kind.RETRY, attempt.invoke(3).getKind());
        JsonNode claim = attempt.checkpoint.deepCopy();
        attempt.credentials =
                call -> {
                    throw new IOException("temporary fixture failure");
                };
        assertEquals(MutationAttempt.Kind.RETRY, attempt.invoke(3).getKind());
        assertEquals(claim, attempt.checkpoint);
        assertEquals(1, attempt.requests);
        attempt.credentials = call -> new SecretString("test-access-token");
        attempt.respond(403, "{\"error\":{\"code\":10}}");
        assertEquals("uncertain", attempt.invoke(3).getBranch());
        assertEquals(2, attempt.requests);
    }

    @Test
    void rejectsOversizedTemplateBeforeDispatch() throws Exception {
        Attempt attempt = new Attempt();
        List<String> parameters =
                Collections.nCopies(50, String.join("", Collections.nCopies(1024, "&")));
        SendTemplateMessageInput template =
                new SendTemplateMessageInput("123", "123456", "greeting", "en_US", parameters);
        WhatsAppClient client =
                new WhatsAppClient(
                        attempt.credentials,
                        "https://graph.facebook.com/v25.0",
                        req -> {
                            throw new AssertionError("Oversized payload must not dispatch");
                        },
                        512);
        assertEquals(
                "defect",
                client.sendTemplateMessage()
                        .invoke(
                                attempt.next("sendTemplateMessage", "whatsapp-business", 3),
                                template)
                        .getBranch());
    }
}
