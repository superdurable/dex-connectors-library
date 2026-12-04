// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.time.Clock;

class LambdaSigningTest {
    @Test
    void signsTemporaryCredentialsAndKeepsEscapedProviderEchoOutOfResults() throws Exception {
        LambdaClient client =
                new LambdaClient(
                        "eu-west-1",
                        "https://example.com",
                        1024,
                        ignored ->
                                new LambdaCredentials(
                                        new SecretString("synthetic-id"),
                                        new SecretString("synthetic-secret"),
                                        new SecretString("session-value")),
                        request -> {
                            assertEquals(
                                    "session-value",
                                    request.getHeaders().get("X-Amz-Security-Token"));
                            assertTrue(
                                    request.getHeaders()
                                            .get("Authorization")
                                            .contains(
                                                    "SignedHeaders=host;x-amz-date;x-amz-security-token"));
                            byte[] response =
                                    "{\"Configuration\":{\"FunctionName\":\"test-function\",\"FunctionArn\":\"arn:\\u0073ession-value\"}}"
                                            .getBytes(StandardCharsets.UTF_8);
                            return ProviderHttpResponse.buffered(200, null, response);
                        },
                        Clock.systemUTC());
        QueryAttempt<FunctionDetails> attempt =
                client.getFunction().invoke(null, new GetFunctionInput("test-function"));
        assertEquals("defect", attempt.getBranch());
        assertEquals("", attempt.getValue().arn);
        assertEquals(FailureKind.AUTHENTICATION, attempt.getFailure().getKind());
    }

    @Test
    void signsPaginationWithEncodedSpaceAndPlus() throws Exception {
        LambdaClient client =
                new LambdaClient(
                        "eu-west-1",
                        "https://example.com/test+root",
                        1024,
                        ignored ->
                                new LambdaCredentials(
                                        new SecretString("synthetic-id"),
                                        new SecretString("synthetic-secret"),
                                        null),
                        request -> {
                            assertEquals(
                                    "https://example.com/test+root/2015-03-31/functions?Marker=next%20%2B%26%2A~&MaxItems=2",
                                    request.getUrl());
                            byte[] response =
                                    "{\"Functions\":[],\"NextMarker\":\"resume\"}"
                                            .getBytes(StandardCharsets.UTF_8);
                            return ProviderHttpResponse.buffered(200, null, response);
                        },
                        Clock.systemUTC());
        QueryAttempt<FunctionPage> attempt =
                client.listFunctions().invoke(null, new ListFunctionsInput("next +&*~", 2));
        assertEquals("listed", attempt.getBranch());
        assertEquals("resume", attempt.getValue().nextMarker);
    }
}
