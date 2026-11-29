// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.util.*;

/** Immutable Greenhouse credential material for static or coordinated project providers. */
public final class GreenhouseCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    final SecretString accessToken;

    /**
     * Bind the integration credentials. An empty access token requests a first exchange with a
     * refreshing provider.
     */
    public GreenhouseCredentials(
            String clientId, SecretString clientSecret, SecretString accessToken) {
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
    }

    /**
     * Resolve stored credentials on each call and persist complete replacements through the Dex
     * project.
     */
    public static RefreshingProjectCredentialProvider<GreenhouseCredentials> fromProject(
            LoadedProject project, String connectionName) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(),
                new ConnectionKey("greenhouse", connectionName),
                fields -> decode(fields, false),
                GreenhouseCredentials::encode,
                fields -> decode(fields, true));
    }

    private static ObjectNode encode(GreenhouseCredentials keys) {
        ObjectNode result = GreenhouseClient.JSON.createObjectNode();
        for (String name : FIELDS.getCredentialFieldNames())
            result.put(name, FIELDS.readCredentialField(keys, name));
        return result;
    }

    private static GreenhouseCredentials decode(ObjectNode material, boolean shared) {
        material.fields()
                .forEachRemaining(field -> {
                    if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                            || !(field.getValue().isTextual() || field.getValue().isNull()))
                        throw new IllegalArgumentException("Invalid Greenhouse credential field");
                });
        String id = material.path("client_id").asText(""),
                secret = material.path("client_secret").asText(""),
                token = material.path("access_token").asText("");
        if (id.isEmpty() || (shared ? token.isEmpty() : secret.isEmpty()))
            throw new IllegalArgumentException("Incomplete Greenhouse credential");
        return new GreenhouseCredentials(id, new SecretString(secret), new SecretString(token));
    }

    boolean hasClientId() {
        return !clientId.isEmpty();
    }

    static final CredentialFieldAccessor<GreenhouseCredentials> FIELDS =
            new CredentialFieldAccessor<GreenhouseCredentials>() {
                private final Set<String> names =
                        Collections.unmodifiableSet(
                                new HashSet<>(
                                        Arrays.asList(
                                                "client_id", "client_secret", "access_token")));

                public Set<String> getCredentialFieldNames() {
                    return names;
                }

                public String readCredentialField(GreenhouseCredentials keys, String field) {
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

                public GreenhouseCredentials withCredentialFields(
                        GreenhouseCredentials keys, Map<String, String> replacements) {
                    return new GreenhouseCredentials(
                            replacements.getOrDefault("client_id", keys.clientId),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "client_secret", keys.clientSecret.reveal())),
                            new SecretString(
                                    replacements.getOrDefault(
                                            "access_token", keys.accessToken.reveal())));
                }

                public String readAuthMethodId(GreenhouseCredentials keys) {
                    return null;
                }
            };
}
