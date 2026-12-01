// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.util.UUID;

class ManagementApiTest {
    private final Call call =
            Call.create(
                    CallId.of(UUID.randomUUID().toString()),
                    new ConnectionRef("rabbitmq", "rabbitmq"),
                    new OperationRef("rabbitmq", "getQueueMetrics"),
                    null,
                    1);

    private QueryAttempt<QueueMetrics> read(String body, long limit) throws Exception {
        RabbitMQClient client =
                new RabbitMQClient(
                        c ->
                                new RabbitMQCredentials(
                                        "observer", new SecretString("fixture-private")),
                        "https://management.example",
                        request ->
                                ProviderHttpResponse.buffered(
                                        200, null, body.getBytes(StandardCharsets.UTF_8)),
                        limit);
        return client.getQueueMetrics().invoke(call, new GetQueueMetricsInput("/", "work"));
    }

    @Test
    void enforcesResponseBoundAndNumericTypes() throws Exception {
        String prefix =
                "{\"vhost\":\"/\",\"name\":\"work\",\"consumers\":1,\"state\":\"running\",\"messages\":";
        assertEquals(Long.MAX_VALUE, read(prefix + Long.MAX_VALUE + "}", 1024).getValue().messages);
        assertEquals(FailureKind.RESPONSE_TOO_LARGE, read(prefix + "1}", 3).getFailure().getKind());
        for (String value :
                new String[] {"1.0", "9223372036854775808", "-1", "\"wrong\",\"MESSAGES\":1"})
            assertEquals("invalidResponse", read(prefix + value + "}", 1024).getBranch(), value);
        assertTrue(read(prefix + "null}", 1024).isRetry());
    }

    @Test
    void rejectsInvalidEndpointsAndIdentitiesBeforeDispatch() throws Exception {
        for (String endpoint :
                new String[] {
                    "",
                    "https://broker.example/api",
                    "https://broker.example/a/..",
                    "https://user@broker.example",
                    "http://broker.example"
                })
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            new RabbitMQClient(
                                    call -> null,
                                    endpoint,
                                    request -> {
                                        throw new AssertionError();
                                    },
                                    1024),
                    endpoint);
        RabbitMQClient client =
                new RabbitMQClient(
                        c -> new RabbitMQCredentials("observer:admin", new SecretString("dummy")),
                        "https://broker.example",
                        request -> {
                            throw new AssertionError();
                        },
                        1024);
        assertEquals(
                FailureKind.AUTHENTICATION,
                client.getQueueMetrics()
                        .invoke(call, new GetQueueMetricsInput("/", "work"))
                        .getFailure()
                        .getKind());
        for (String value : new String[] {"", "bad\nname", "a\u0085", "\ud800"})
            assertEquals(
                    FailureKind.VALIDATION,
                    client.getQueueMetrics()
                            .invoke(call, new GetQueueMetricsInput("/", value))
                            .getFailure()
                            .getKind());
        assertEquals("%2F%E6%B5%8B%E8%AF%95%20%25%3F%23", RabbitMQClient.segment("/测试 %?#"));
    }
}
