// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.AwsCredentials;
import software.amazon.awssdk.auth.credentials.AwsSessionCredentials;

import java.util.Objects;

/** Secret AWS signing material resolved per Lambda request. */
public final class LambdaCredentials {
    private final SecretString accessKey;
    private final SecretString secretKey;
    private final SecretString sessionToken;

    /** Bind an access key pair and optional session token. */
    public LambdaCredentials(
            SecretString accessKey, SecretString secretKey, SecretString sessionToken) {
        this.accessKey = Objects.requireNonNull(accessKey);
        this.secretKey = Objects.requireNonNull(secretKey);
        this.sessionToken = sessionToken;
    }

    AwsCredentials identity() {
        String access = accessKey.reveal();
        String secret = secretKey.reveal();
        String session = sessionToken == null ? "" : sessionToken.reveal();
        if (access.isEmpty()
                || secret.isEmpty()
                || !ProviderHttp.isHeaderSafeCredential(access)
                || !ProviderHttp.isHeaderSafeCredential(secret)
                || !session.isEmpty() && !ProviderHttp.isHeaderSafeCredential(session)) {
            throw new IllegalArgumentException("Invalid Lambda credentials");
        }
        return session.isEmpty()
                ? AwsBasicCredentials.create(access, secret)
                : AwsSessionCredentials.create(access, secret, session);
    }

    boolean appearsIn(String value) {
        return contains(accessKey, value)
                || contains(secretKey, value)
                || contains(sessionToken, value);
    }

    private static boolean contains(SecretString secret, String value) {
        return secret != null && !secret.reveal().isEmpty() && value.contains(secret.reveal());
    }

    static LambdaCredentials decode(ObjectNode stored) {
        stored.fields()
                .forEachRemaining(
                        field -> {
                            if (!java.util.Arrays.asList(
                                                    "access_key_id",
                                                    "secret_access_key",
                                                    "session_token")
                                            .contains(field.getKey())
                                    || !(field.getValue().isTextual()
                                            || field.getValue().isNull())) {
                                throw new IllegalArgumentException(
                                        "Invalid Lambda credential fields");
                            }
                        });
        return new LambdaCredentials(
                secret(stored.path("access_key_id")),
                secret(stored.path("secret_access_key")),
                secret(stored.path("session_token")));
    }

    private static SecretString secret(JsonNode node) {
        return new SecretString(node.asText(""));
    }
}
