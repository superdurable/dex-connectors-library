// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.time.*;
import java.util.*;

class GroupRobotDecisionTest {
    static final SendGroupRobotMessageInput TEXT =
            new SendGroupRobotMessageInput("text", "部署完成", null, null);

    static final class Attempt {
        final CallId id = CallId.of(UUID.randomUUID().toString());
        JsonNode checkpoint;
        int number;
        int requests;
        CredentialProvider<WeComCredentials> credentials =
                call -> WeComCredentials.groupRobot(new SecretString("fixture-robot-key"));
        ProviderHttpTransport transport;

        MutationAttempt<SentGroupRobotMessage> invoke(int maxSends) throws Exception {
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
                                                return WeComClient.JSON.convertValue(
                                                        checkpoint, (Class<?>) arguments[0]);
                                            case "recordHeartbeat":
                                                checkpoint =
                                                        WeComClient.JSON.valueToTree(arguments[0]);
                                                return null;
                                            default:
                                                throw new UnsupportedOperationException(
                                                        method.getName());
                                        }
                                    });
            WeComClient client =
                    new WeComClient(
                            credentials,
                            "https://qyapi.weixin.qq.com",
                            req -> {
                                requests++;
                                return transport.send(req);
                            },
                            512);
            return client.sendGroupRobotMessage()
                    .invoke(
                            Call.create(
                                    id,
                                    new ConnectionRef("wecom", "wecom-robot"),
                                    new OperationRef("wecom", "sendGroupRobotMessage"),
                                    context,
                                    maxSends),
                            TEXT);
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
        attempt.respond(200, "{\"errcode\":0}");
        assertEquals("sent", attempt.invoke(3).getBranch());
        attempt.credentials =
                call -> {
                    throw new AssertionError("accepted marker must finish without credentials");
                };
        SentGroupRobotMessage restored = attempt.invoke(3).getValue();
        assertEquals(12, restored.contentBytes);
        assertEquals("text", restored.messageType);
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
                                        throw new IOException("fixture-robot-key");
                                    }
                                },
                                null);
        MutationAttempt<?> result = attempt.invoke(3);
        assertEquals("uncertain", result.getBranch());
        assertEquals(FailureKind.TRANSPORT, result.getFailure().getKind());
        assertFalse(result.getFailure().getMessage().contains("fixture-robot-key"));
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
        attempt.credentials =
                call -> WeComCredentials.groupRobot(new SecretString("fixture-robot-key"));
        attempt.respond(403, "{\"errcode\":60020}");
        assertEquals("uncertain", attempt.invoke(3).getBranch());
        assertEquals(2, attempt.requests);
    }

    @Test
    void capsAmbiguousRefusalsAndRejectsWrongSenderMethod() throws Exception {
        Attempt attempt = new Attempt();
        attempt.respond(400, "{\"msgid\":\"possible-post\"}");
        assertEquals("uncertain", attempt.invoke(1).getBranch());
        attempt = new Attempt();
        attempt.credentials =
                call -> WeComCredentials.application("corp", "123", new SecretString("sample"));
        assertEquals("defect", attempt.invoke(3).getBranch());
        assertEquals(0, attempt.requests);
    }

    @Test
    void validatesUtf8AndMentions() {
        String text = String.join("", Collections.nCopies(1024, "é"));
        assertTrue(new SendGroupRobotMessageInput("text", text, null, null).valid());
        assertFalse(new SendGroupRobotMessageInput("text", text + "a", null, null).valid());
        assertFalse(
                new SendGroupRobotMessageInput(
                                "markdown", "text", Collections.singletonList("@all"), null)
                        .valid());
        for (String value : Arrays.asList("x|y", " ", "é", "\ud800", null))
            assertFalse(
                    new SendGroupRobotMessageInput(
                                    "text", "post", null, Collections.singletonList(value))
                            .valid());
    }
}
