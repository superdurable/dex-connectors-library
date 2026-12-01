// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

class ApplicationMessageDecisionTest {
    static final WeComCredentials MATERIAL =
            WeComCredentials.application("corp123", "1000002", new SecretString("fixture-secret"));
    static final SendApplicationMessageInput INPUT =
            new SendApplicationMessageInput(true, null, null, null, "text", "<alert>&", false);

    static ProviderHttpResponse json(int status, String value) {
        return ProviderHttpResponse.buffered(status, null, value.getBytes(StandardCharsets.UTF_8));
    }

    static ProviderHttpResponse token() {
        return json(200, "{\"errcode\":0,\"access_token\":\"fake-token\",\"expires_in\":7200}");
    }

    @Test
    void cachesPerSecretAndSerializesConcurrentExchanges() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        CountDownLatch started = new CountDownLatch(1), release = new CountDownLatch(1);
        WeComClient client =
                new WeComClient(
                        call -> MATERIAL,
                        "https://qyapi.weixin.qq.com",
                        req -> {
                            requests.incrementAndGet();
                            started.countDown();
                            try {
                                if (!release.await(5, TimeUnit.SECONDS))
                                    throw new AssertionError("exchange timed out");
                            } catch (InterruptedException interrupted) {
                                Thread.currentThread().interrupt();
                                throw new java.io.InterruptedIOException("Interrupted fixture");
                            }
                            return token();
                        },
                        512);
        ExecutorService pool = Executors.newFixedThreadPool(4);
        try {
            List<Future<String>> tokens = new ArrayList<>();
            for (int i = 0; i < 4; i++)
                tokens.add(
                        pool.submit(() -> client.tokens.slot(MATERIAL).resolve(client, MATERIAL)));
            assertTrue(started.await(5, TimeUnit.SECONDS));
            release.countDown();
            for (Future<String> future : tokens)
                assertEquals("fake-token", future.get(5, TimeUnit.SECONDS));
            assertEquals(1, requests.get());
            WeComCredentials rotated =
                    WeComCredentials.application(
                            "corp123", "1000002", new SecretString("different-secret"));
            assertEquals("fake-token", client.tokens.slot(rotated).resolve(client, rotated));
            assertEquals(2, requests.get());
            client.tokens.slot(MATERIAL).invalidate("obsolete-token");
            client.tokens.slot(MATERIAL).resolve(client, MATERIAL);
            assertEquals(2, requests.get());
        } finally {
            release.countDown();
            pool.shutdownNow();
        }
    }

    @Test
    void cutoffStopsAnUnconfirmedSendBeforeItResolvesCredentials() throws Exception {
        AtomicInteger reads = new AtomicInteger(), sends = new AtomicInteger();
        WeComStepAttempts attempts = new WeComStepAttempts();
        WeComClient client =
                new WeComClient(
                        c -> {
                            reads.incrementAndGet();
                            return MATERIAL;
                        },
                        "https://qyapi.weixin.qq.com",
                        req -> {
                            if (req.getMethod().equals("GET")) return token();
                            sends.incrementAndGet();
                            return json(500, "");
                        },
                        512);
        assertEquals(
                MutationAttempt.Kind.RETRY,
                client.sendApplicationMessage()
                        .invoke(attempts.next("sendApplicationMessage", "wecom-app", 3), INPUT)
                        .getKind());
        attempts.firstAttemptAt = Instant.now().minus(Duration.ofMinutes(230));
        assertEquals(
                "uncertain",
                client.sendApplicationMessage()
                        .invoke(attempts.next("sendApplicationMessage", "wecom-app", 3), INPUT)
                        .getBranch());
        assertEquals(1, sends.get());
        assertEquals(1, reads.get());
    }

    @Test
    void restoredMessageIdDoesNotDispatchAgain() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        WeComStepAttempts attempts = new WeComStepAttempts();
        WeComClient client =
                new WeComClient(
                        c -> MATERIAL,
                        "https://qyapi.weixin.qq.com",
                        req -> {
                            requests.incrementAndGet();
                            return req.getMethod().equals("GET")
                                    ? token()
                                    : json(
                                            200,
                                            "{\"errcode\":0,\"msgid\":\"accepted-42\",\"invaliduser\":\"a|b\"}");
                        },
                        512);
        assertEquals(
                Arrays.asList("a", "b"),
                client.sendApplicationMessage()
                        .invoke(attempts.next("sendApplicationMessage", "wecom-app", 3), INPUT)
                        .getValue()
                        .invalidUserIds);
        SentApplicationMessage restored =
                client.sendApplicationMessage()
                        .invoke(attempts.next("sendApplicationMessage", "wecom-app", 3), INPUT)
                        .getValue();
        assertEquals("accepted-42", restored.messageId);
        assertTrue(restored.invalidUserIds.isEmpty());
        assertEquals(2, requests.get());
    }

    @Test
    void returnsUncertainWhenAcceptedFieldsAreMalformedOrReflectSecrets() throws Exception {
        for (String fields :
                Arrays.asList(
                        "\"invaliduser\":[]",
                        "\"msgid\":\"echo-fake-token\"",
                        "\"invalidtag\":\"fixture-secret\"")) {
            WeComClient client =
                    new WeComClient(
                            c -> MATERIAL,
                            "https://qyapi.weixin.qq.com",
                            req ->
                                    req.getMethod().equals("GET")
                                            ? token()
                                            : json(200, "{\"errcode\":0," + fields + "}"),
                            512);
            MutationAttempt<?> result =
                    client.sendApplicationMessage()
                            .invoke(
                                    new WeComStepAttempts()
                                            .next("sendApplicationMessage", "wecom-app", 3),
                                    INPUT);
            assertEquals("uncertain", result.getBranch());
            assertEquals(FailureKind.PROTOCOL, result.getFailure().getKind());
        }
    }

    @Test
    void matchesGoRequestBytesAndValidatesRecipients() {
        assertEquals(
                "{\"touser\":\"@all\",\"msgtype\":\"text\",\"agentid\":1000002,\"text\":{\"content\":\"\\u003calert\\u003e\\u0026\"},\"enable_duplicate_check\":1,\"duplicate_check_interval\":14400}",
                new String(INPUT.body(1000002), StandardCharsets.UTF_8));
        assertFalse(
                new SendApplicationMessageInput(
                                true, Arrays.asList("member"), null, null, "text", "a", false)
                        .valid());
        assertFalse(
                new SendApplicationMessageInput(
                                false, null, Arrays.asList("01"), null, "text", "a", false)
                        .valid());
        assertFalse(
                new SendApplicationMessageInput(true, null, null, null, "markdown", "a", true)
                        .valid());
    }
}
