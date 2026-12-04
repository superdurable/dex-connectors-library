// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.util.*;

/** Immutable Pinterest credential material for static or coordinated project providers. */
public final class PinterestCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;
    private final SecretString refreshToken;

    /** Bind OAuth application and refresh credentials together with the current access token. */
    public PinterestCredentials(
            String clientId,
            SecretString clientSecret,
            SecretString accessToken,
            SecretString refreshToken) {
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.refreshToken = Objects.requireNonNull(refreshToken);
        this.accessToken = Objects.requireNonNull(accessToken);
    }

    /**
     * Resolve stored credentials on each call and persist complete replacements through the Dex
     * project.
     */
    public static RefreshingProjectCredentialProvider<PinterestCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("pinterest", connectionName),
                value -> decode(value, false),
                PinterestCredentials::encode,
                value -> decode(value, true));
    }

    private static ObjectNode encode(PinterestCredentials keys) {
        ObjectNode result = PinterestClient.JSON.createObjectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static PinterestCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(
                        field -> {
                            if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid Pinterest credential field");
                        });
        String id = material.path("oauth_client_id").asText(""),
                secret = material.path("oauth_client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty()
                || token.isEmpty()
                || (!shared
                        && (secret.isEmpty()
                                || material.path("refresh_token").asText("").isEmpty())))
            throw new IllegalArgumentException("Incomplete Pinterest credential");
        return new PinterestCredentials(
                id,
                new SecretString(secret),
                new SecretString(token),
                new SecretString(material.path("refresh_token").asText("")));
    }

    boolean containsSecret(String text) {
        for (SecretString field : Arrays.asList(accessToken, clientSecret, refreshToken)) {
            String secret = field.reveal();
            if (!secret.isEmpty() && text.contains(secret)) return true;
        }
        return false;
    }

    boolean hasAccess() {
        return !clientId.isEmpty()
                && ProviderHttp.isHeaderSafeCredential(accessToken.reveal())
                && !accessToken.reveal().isEmpty();
    }

    static final CredentialFieldAccessor<PinterestCredentials> FIELDS =
            new CredentialFieldAccessor<PinterestCredentials>() {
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

                public String readCredentialField(PinterestCredentials keys, String field) {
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

                public PinterestCredentials withCredentialFields(
                        PinterestCredentials keys, Map<String, String> replacements) {
                    return new PinterestCredentials(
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

                public String readAuthMethodId(PinterestCredentials keys) {
                    return null;
                }
            };
}
