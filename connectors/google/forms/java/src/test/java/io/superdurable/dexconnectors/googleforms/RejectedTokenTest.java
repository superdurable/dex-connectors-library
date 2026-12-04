// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

class RejectedTokenTest {
    static final String OLD = "old-test-material", FRESH = "new-test-material";

    static FormsCredentials token(String value) {
        return FormsCredentials.oauth(
                "", new SecretString(""), new SecretString(value), new SecretString(""));
    }

    @Test
    void refreshOnceAfterUnauthorized() throws Exception {
        checkRecovery(200, "form-title", true, "found");
        checkRecovery(401, "", true, "providerRejected");
        checkRecovery(401, "", false, "providerRejected");
        checkRecovery(200, OLD, true, "invalidResponse");
        checkRecovery(200, FRESH, true, "invalidResponse");
    }

    private static void checkRecovery(
            int secondStatus, String title, boolean canRefresh, String branch) throws Exception {
        List<String> headers = new ArrayList<>();
        List<Call> refreshes = new ArrayList<>();
        RejectedCredentialRefreshingProvider<FormsCredentials> provider =
                new RejectedCredentialRefreshingProvider<FormsCredentials>() {
                    public FormsCredentials resolve(Call call) {
                        return token(OLD);
                    }

                    public FormsCredentials resolveAfterRejection(
                            Call call, CredentialRefreshDriver<FormsCredentials> driver)
                            throws IOException {
                        refreshes.add(call);
                        if (!canRefresh) throw new IOException("test exchange unavailable");
                        return token(FRESH);
                    }
                };
        FormsClient client =
                new FormsClient(
                        "https://forms.googleapis.com",
                        0,
                        0,
                        provider,
                        request -> {
                            headers.add(request.getHeaders().get("Authorization"));
                            int status = headers.size() == 1 ? 401 : secondStatus;
                            String body =
                                    status == 200
                                            ? "{\"formId\":\"formA\",\"info\":{\"title\":\""
                                                    + title
                                                    + "\"}}"
                                            : "{}";
                            return ProviderHttpResponse.buffered(
                                    status,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        });
        Call call =
                Call.create(
                        CallId.of("61a2326b-dea4-5c92-987e-58e7d98bc451"),
                        new ConnectionRef("google", "forms"),
                        new OperationRef("google-forms", "getForm"),
                        null,
                        1);
        assertEquals(branch, client.getForm().invoke(call, new GetFormInput("formA")).getBranch());
        assertEquals(Collections.singletonList(call), refreshes);
        assertEquals(
                canRefresh
                        ? Arrays.asList("Bearer " + OLD, "Bearer " + FRESH)
                        : Collections.singletonList("Bearer " + OLD),
                headers);
    }
}
