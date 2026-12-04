// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable Basecamp credential material for static or coordinated project providers. */
public final class BasecampCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;
    private final SecretString refreshToken;

    /**
     * Bind Basecamp application credentials and the access and refresh tokens returned by OAuth.
     */
    public BasecampCredentials(
            String clientId,
            SecretString clientSecret,
            SecretString accessToken,
            SecretString refreshToken) {
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
    }

    /**
     * Resolve stored credentials on each call and persist complete replacements through the Dex
     * project.
     */
    public static RefreshingProjectCredentialProvider<BasecampCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("basecamp", connectionName),
                fields -> decode(fields, false),
                BasecampCredentials::encode,
                fields -> decode(fields, true));
    }

    boolean hasWriteCredentials() {
        return !clientId.isEmpty()
                && !clientSecret.reveal().isEmpty()
                && !refreshToken.reveal().isEmpty();
    }

    private static ObjectNode encode(BasecampCredentials keys) {
        ObjectNode result =
                com.fasterxml.jackson.databind.node.JsonNodeFactory.instance.objectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static BasecampCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(
                        field -> {
                            if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid Basecamp credential field");
                        });
        String refresh = material.path("refresh_token").asText("");
        String id = material.path("oauth_client_id").asText(""),
                secret = material.path("oauth_client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty() || token.isEmpty() || (!shared && (secret.isEmpty() || refresh.isEmpty())))
            throw new IllegalArgumentException("Incomplete Basecamp credential");
        return new BasecampCredentials(
                id, new SecretString(secret), new SecretString(token), new SecretString(refresh));
    }

    static final CredentialFieldAccessor<BasecampCredentials> FIELDS =
            new CredentialFieldAccessor<BasecampCredentials>() {
                private final Set<String> names =
                        Collections.unmodifiableSet(
                                new HashSet<>(
                                        Arrays.asList(
                                                "oauth_client_id",
                                                "oauth_client_secret",
                                                "access_token",
                                                "refresh_token")));

                public Set<String> getCredentialFieldNames() {
                    return names;
                }

                public String readCredentialField(BasecampCredentials keys, String field) {
                    switch (field) {
                        case "oauth_client_id":
                            return keys.clientId;
                        case "oauth_client_secret":
                            return keys.clientSecret.reveal();
                        case "refresh_token":
                            return keys.refreshToken.reveal();
                        case "access_token":
                            return keys.accessToken.reveal();
                        default:
                            return "";
                    }
                }

                public BasecampCredentials withCredentialFields(
                        BasecampCredentials keys, Map<String, String> replacements) {
                    return new BasecampCredentials(
                            replacements.getOrDefault("oauth_client_id", keys.clientId),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "oauth_client_secret", keys.clientSecret.reveal())),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "access_token", keys.accessToken.reveal())),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "refresh_token", keys.refreshToken.reveal())));
                }

                public String readAuthMethodId(BasecampCredentials keys) {
                    return null;
                }
            };
}
