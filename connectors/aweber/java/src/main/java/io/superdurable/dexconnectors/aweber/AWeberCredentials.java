// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aweber;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable AWeber credential material for static or coordinated project providers. */
public final class AWeberCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;
    private final SecretString refreshToken;

    /** Bind AWeber application credentials and the access and refresh tokens returned by OAuth. */
    public AWeberCredentials(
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
    public static RefreshingProjectCredentialProvider<AWeberCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("aweber", connectionName),
                fields -> decode(fields, false),
                AWeberCredentials::encode,
                fields -> decode(fields, true));
    }

    boolean hasRefreshCredentials() {
        return !clientId.isEmpty()
                && !clientSecret.reveal().isEmpty()
                && !refreshToken.reveal().isEmpty();
    }

    private static ObjectNode encode(AWeberCredentials keys) {
        ObjectNode result =
                com.fasterxml.jackson.databind.node.JsonNodeFactory.instance.objectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static AWeberCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(field -> {
                    if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                            || !(field.getValue().isTextual() || field.getValue().isNull()))
                        throw new IllegalArgumentException("Invalid AWeber credential field");
                });
        String refresh = material.path("refresh_token").asText("");
        String id = material.path("oauth_client_id").asText(""),
                secret = material.path("oauth_client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty() || token.isEmpty() || (!shared && (secret.isEmpty() || refresh.isEmpty())))
            throw new IllegalArgumentException("Incomplete AWeber credential");
        return new AWeberCredentials(
                id, new SecretString(secret), new SecretString(token), new SecretString(refresh));
    }

    static final CredentialFieldAccessor<AWeberCredentials> FIELDS =
            new CredentialFieldAccessor<AWeberCredentials>() {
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

                public String readCredentialField(AWeberCredentials keys, String field) {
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

                public AWeberCredentials withCredentialFields(
                        AWeberCredentials keys, Map<String, String> replacements) {
                    return new AWeberCredentials(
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

                public String readAuthMethodId(AWeberCredentials keys) {
                    return null;
                }
            };
}
