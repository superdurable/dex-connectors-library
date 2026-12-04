// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable Spotify credential material for static or coordinated project providers. */
public final class SpotifyCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;
    private final SecretString refreshToken;

    /**
     * Bind optional OAuth application and refresh credentials together with the current access
     * token.
     */
    public SpotifyCredentials(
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
    public static RefreshingProjectCredentialProvider<SpotifyCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("spotify", connectionName),
                SpotifyCredentials::decode,
                SpotifyCredentials::encode,
                SpotifyCredentials::decode);
    }

    private static ObjectNode encode(SpotifyCredentials keys) {
        ObjectNode result = SpotifyClient.JSON.createObjectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static SpotifyCredentials decode(ObjectNode material) {
        material.fields()
                .forEachRemaining(
                        field -> {
                            if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                                throw new IllegalArgumentException(
                                        "Invalid Spotify credential field");
                        });
        String id = material.path("oauth_client_id").asText(""),
                secret = material.path("oauth_client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (token.isEmpty()) throw new IllegalArgumentException("Incomplete Spotify credential");
        return new SpotifyCredentials(
                id,
                new SecretString(secret),
                new SecretString(token),
                new SecretString(material.path("refresh_token").asText("")));
    }

    static final CredentialFieldAccessor<SpotifyCredentials> FIELDS =
            new CredentialFieldAccessor<SpotifyCredentials>() {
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

                public String readCredentialField(SpotifyCredentials keys, String field) {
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

                public SpotifyCredentials withCredentialFields(
                        SpotifyCredentials keys, Map<String, String> replacements) {
                    return new SpotifyCredentials(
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

                public String readAuthMethodId(SpotifyCredentials keys) {
                    return null;
                }
            };
}
