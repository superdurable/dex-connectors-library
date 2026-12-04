// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable OKKI credential material for static or coordinated project providers. */
public final class OkkiCredentials {
    private final boolean shared;
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;

    /**
     * Bind the integration credentials. An empty access token requests a first exchange with a
     * refreshing provider.
     */
    public OkkiCredentials(String clientId, SecretString clientSecret, SecretString accessToken) {
        this(clientId, clientSecret, accessToken, false);
    }

    private OkkiCredentials(
            String clientId, SecretString clientSecret, SecretString accessToken, boolean shared) {
        this.shared = shared;
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
    }

    /**
     * Resolve stored credentials on each call and persist complete replacements through the Dex
     * project.
     */
    public static RefreshingProjectCredentialProvider<OkkiCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("okki", connectionName),
                fields -> decode(fields, false),
                OkkiCredentials::encode,
                fields -> decode(fields, true));
    }

    private static ObjectNode encode(OkkiCredentials keys) {
        ObjectNode result = OkkiClient.JSON.createObjectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static OkkiCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(
                        field -> {
                            if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                                throw new IllegalArgumentException("Invalid Okki credential field");
                        });
        String id = material.path("client_id").asText(""),
                secret = material.path("client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty() || (shared ? token.isEmpty() : secret.isEmpty()))
            throw new IllegalArgumentException("Incomplete Okki credential");
        return new OkkiCredentials(id, new SecretString(secret), new SecretString(token), shared);
    }

    boolean hasClientCredentials() {
        return !clientId.isEmpty() && (!clientSecret.reveal().isEmpty() || shared);
    }

    static final CredentialFieldAccessor<OkkiCredentials> FIELDS =
            new CredentialFieldAccessor<OkkiCredentials>() {
                private final Set<String> names =
                        Collections.unmodifiableSet(
                                new HashSet<>(
                                        Arrays.asList(
                                                "client_id", "client_secret", "access_token")));

                public Set<String> getCredentialFieldNames() {
                    return names;
                }

                public String readCredentialField(OkkiCredentials keys, String field) {
                    switch (field) {
                        case "client_id":
                            return keys.clientId;
                        case "client_secret":
                            return keys.clientSecret.reveal();
                        case "access_token":
                            return keys.accessToken.reveal();
                        default:
                            return "";
                    }
                }

                public OkkiCredentials withCredentialFields(
                        OkkiCredentials keys, Map<String, String> replacements) {
                    return new OkkiCredentials(
                            replacements.getOrDefault("client_id", keys.clientId),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "client_secret", keys.clientSecret.reveal())),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "access_token", keys.accessToken.reveal())),
                            keys.shared);
                }

                public String readAuthMethodId(OkkiCredentials keys) {
                    return null;
                }
            };
}
