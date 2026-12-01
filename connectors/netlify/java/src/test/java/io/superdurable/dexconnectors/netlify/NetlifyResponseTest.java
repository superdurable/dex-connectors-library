// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

class NetlifyResponseTest {
    @Test
    void escapedTokenCannotAppearInSiteOrDeployReceipts() throws Exception {
        NetlifyClient client =
                new NetlifyClient(
                        call -> new SecretString("secret-token"),
                        "https://api.netlify.com",
                        request ->
                                ProviderHttpResponse.buffered(
                                        request.getMethod().equals("GET") ? 200 : 201,
                                        null,
                                        "{\"id\":\"secret-\\u0074oken\"}"
                                                .getBytes(StandardCharsets.UTF_8)),
                        1024);
        QueryAttempt<Site> site = client.getSite().invoke(null, new GetSiteInput("site"));
        assertEquals("invalidResponse", site.getBranch());
        assertEquals("", site.getValue().id);
        MutationAttempt<Deploy> cancelled =
                client.cancelDeploy().invoke(null, new CancelDeployInput("deploy"));
        assertEquals(MutationAttempt.Kind.RETRY, cancelled.getKind());
        assertEquals(FailureKind.PROTOCOL, cancelled.getFailure().getKind());
    }

    @Test
    void bothDeployPathSegmentsUseGoEscaping() throws Exception {
        NetlifyClient client =
                new NetlifyClient(
                        call -> new SecretString("token"),
                        "https://api.netlify.com",
                        request -> {
                            assertEquals(
                                    "https://api.netlify.com/sites/a%2Fb/deploys/%20%21%27%28%29%2A$&+=:@",
                                    request.getUrl());
                            return ProviderHttpResponse.buffered(
                                    200,
                                    null,
                                    "{\"id\":\"deploy\",\"state\":null}"
                                            .getBytes(StandardCharsets.UTF_8));
                        },
                        1024);
        QueryAttempt<Deploy> result =
                client.getDeploy().invoke(null, new GetDeployInput("a/b", " !'()*$&+=:@"));
        assertEquals("found", result.getBranch());
        assertEquals("", result.getValue().state);
    }
}
