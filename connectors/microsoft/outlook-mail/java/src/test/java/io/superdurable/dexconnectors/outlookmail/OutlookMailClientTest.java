// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.CredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.RejectedCredentialRefreshingProvider;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

final class OutlookMailClientTest {
    @Test
    void refreshesOncePerOperationEvenWhenAnAttachmentRequestAlsoGets401() throws Exception {
        AtomicInteger sends = new AtomicInteger();
        AtomicInteger refreshes = new AtomicInteger();
        RejectedCredentialRefreshingProvider<OutlookCredentials> credentials =
                new RejectedCredentialRefreshingProvider<OutlookCredentials>() {
                    @Override public OutlookCredentials resolve(Call call) { return delegated("original-token"); }

                    @Override public OutlookCredentials resolveAfterRejection(Call call,
                            CredentialRefreshDriver<OutlookCredentials> driver) {
                        refreshes.incrementAndGet();
                        return delegated("updated-token");
                    }
                };
        OutlookMailClient client = new OutlookMailClient(credentials, "", 4_194_304L, request -> {
            int send = sends.incrementAndGet();
            boolean isAttachmentList = request.getUrl().startsWith(OutlookMailClient.GRAPH_API + "/me/messages/msg/attachments?");
            assertEquals(send == 3, isAttachmentList);
            assertEquals("Bearer " + (send == 1 ? "original-token" : "updated-token"), request.getHeaders().get("Authorization"));
            if (send == 2) return response(200, "{\"id\":\"msg\",\"hasAttachments\":true}");
            return response(401, "{}");
        }, request -> { throw new AssertionError("Unexpected direct token exchange"); }, Clock.systemUTC());
        QueryAttempt<Message> result = client.getMessage().invoke(call(), new GetMessageInput("msg"));
        assertEquals("providerRejected", result.getBranch());
        assertEquals(FailureKind.AUTHENTICATION, result.getFailure().getKind());
        assertEquals(3, sends.get());
        assertEquals(1, refreshes.get());
    }

    @Test
    void refusesSuccessfulResponseThatReflectsAnEncodedBearerToken() throws Exception {
        OutlookMailClient client = new OutlookMailClient(call -> delegated("synthetic-bearer"), "", 4096,
                request -> response(200, "{\"id\":\"msg\",\"body\":{\"content\":\"synthetic" + "\\u002d" + "bearer\"}}"),
                request -> { throw new AssertionError("Unexpected token exchange"); }, Clock.systemUTC());
        QueryAttempt<Message> result = client.getMessage().invoke(call(), new GetMessageInput("msg"));
        assertEquals("invalidResponse", result.getBranch());
        assertEquals(FailureKind.PROTOCOL, result.getFailure().getKind());
        assertEquals("", result.getValue().text);
    }

    private static OutlookCredentials delegated(String accessToken) {
        return new OutlookCredentials(OutlookMailClient.DELEGATED, new SecretString(accessToken),
                new SecretString(""), "", new SecretString(""), "");
    }

    private static ProviderHttpResponse response(int status, String body) {
        return ProviderHttpResponse.buffered(status, ProviderHttpHeaders.EMPTY, body.getBytes(StandardCharsets.UTF_8));
    }

    private static Call call() {
        return Call.create(CallId.of("3bc29ed3-9858-5ed0-b6e7-5ff11715db72"), new ConnectionRef("microsoft", "outlook-mail-support"),
                new OperationRef(OutlookMailClient.CONNECTOR_ID, "getMessage"), null, 1);
    }
}
