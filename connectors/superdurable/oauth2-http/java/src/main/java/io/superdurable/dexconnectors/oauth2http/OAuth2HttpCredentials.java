// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.util.*;

/** Immutable OAuth 2.0 HTTP credential material for static or coordinated project providers. */
public final class OAuth2HttpCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;
    private final SecretString refreshToken;

    /** Bind OAuth application and refresh credentials together with the current access token. */
    public OAuth2HttpCredentials(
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
    public static RefreshingProjectCredentialProvider<OAuth2HttpCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("oauth2-http", connectionName),
                value -> decode(value, false),
                OAuth2HttpCredentials::encode,
                value -> decode(value, true));
    }

    private static ObjectNode encode(OAuth2HttpCredentials keys) {
        ObjectNode result = OAuth2HttpClient.JSON.createObjectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static OAuth2HttpCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(
                        field -> {
                            if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid OAuth 2.0 HTTP credential field");
                        });
        String id = material.path("oauth_client_id").asText(""),
                secret = material.path("oauth_client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty() || token.isEmpty() || (!shared && secret.isEmpty()))
            throw new IllegalArgumentException("Incomplete OAuth 2.0 HTTP credential");
        return new OAuth2HttpCredentials(
                id,
                new SecretString(secret),
                new SecretString(token),
                new SecretString(material.path("refresh_token").asText("")));
    }

    List<String> secrets() {
        return Arrays.asList(accessToken.reveal(), clientSecret.reveal(), refreshToken.reveal());
    }

    boolean hasAccess() {
        return !clientId.isEmpty()
                && ProviderHttp.isHeaderSafeCredential(accessToken.reveal())
                && !accessToken.reveal().isEmpty();
    }

    static final CredentialFieldAccessor<OAuth2HttpCredentials> FIELDS =
            new CredentialFieldAccessor<OAuth2HttpCredentials>() {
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

                public String readCredentialField(OAuth2HttpCredentials keys, String field) {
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

                public OAuth2HttpCredentials withCredentialFields(
                        OAuth2HttpCredentials keys, Map<String, String> replacements) {
                    return new OAuth2HttpCredentials(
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

                public String readAuthMethodId(OAuth2HttpCredentials keys) {
                    return null;
                }
            };
}
