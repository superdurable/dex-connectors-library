// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.util.Arrays;

class AccountOriginTest {
    private static final String ORIGIN = "https://example.udesk.cn";
    private static final Call CALL =
            Call.create(
                    CallId.of("388bc80a-92a6-58f1-a542-b505391c071d"),
                    new ConnectionRef("udesk", "udesk"),
                    new OperationRef("udesk", "listTicketStatuses"),
                    null,
                    1);

    private static UdeskClient account(String origin, ProviderHttpTransport transport, long limit) {
        return new UdeskClient(
                origin,
                call ->
                        new UdeskClient.Credentials(
                                new SecretString("test@example.invalid"),
                                new SecretString("test-fixture-token")),
                transport,
                limit);
    }

    @Test
    void rejectsNonAccountOriginsBeforeResolvingCredentials() {
        ProviderHttpTransport unused =
                request -> {
                    throw new AssertionError("unexpected request");
                };
        for (String origin :
                Arrays.asList(
                        "",
                        "http://example.udesk.cn",
                        "https://udesk.cn",
                        "https://bad.example",
                        "https://a.b.udesk.cn",
                        "https://-a.udesk.cn",
                        "https://a-.udesk.cn",
                        "https://a.udesk.cn:443",
                        "https://a.udesk.cn/path",
                        "https://user@a.udesk.cn",
                        "https://a.udesk.cn?x",
                        "https://a.udesk.cn#x",
                        "http://127.0.0.2"))
            assertThrows(IllegalArgumentException.class, () -> account(origin, unused, 1), origin);
        for (String origin :
                Arrays.asList(
                        ORIGIN,
                        "https://Tenant-1.udesk.cn/",
                        "http://127.0.0.1:8080",
                        "http://[::1]:8080",
                        "https://localhost:8000"))
            assertDoesNotThrow(() -> account(origin, unused, 1));
        assertThrows(IllegalArgumentException.class, () -> account(ORIGIN, unused, 0));
    }

    @Test
    void honorsSuccessBodyLimitAndClassifiesStatusBeforeReading() throws Exception {
        for (int status : new int[] {200, 401, 403}) {
            UdeskClient client =
                    account(
                            ORIGIN,
                            request ->
                                    ProviderHttpResponse.buffered(
                                            status, ProviderHttpHeaders.EMPTY, new byte[30]),
                            3);
            QueryAttempt<ListTicketStatusesOutput> attempt =
                    client.listTicketStatuses().invoke(CALL, new ListTicketStatusesInput(null));
            assertEquals(
                    status == 200 ? "invalidResponse" : "providerRejected", attempt.getBranch());
            assertEquals(
                    status == 200
                            ? FailureKind.RESPONSE_TOO_LARGE
                            : status == 401
                                    ? FailureKind.AUTHENTICATION
                                    : FailureKind.AUTHORIZATION,
                    attempt.getFailure().getKind());
        }
    }

    @Test
    void retriesNonceFailureBeforeDispatch() throws Exception {
        UdeskClient client =
                account(
                        ORIGIN,
                        request -> {
                            throw new AssertionError("unexpected request");
                        },
                        10);
        QueryAttempt<ListTicketStatusesOutput> attempt =
                new ListTicketStatusesQuery(client, Clock.systemUTC(), () -> null)
                        .invoke(CALL, new ListTicketStatusesInput(false));
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
        assertEquals("", attempt.getBranch());
    }
}
