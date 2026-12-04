// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/** Private credentials for delegated Microsoft Graph access. */
public final class TodoCredentials {
    private static final Set<String> FIELDS = Collections.unmodifiableSet(new HashSet<>(Arrays.asList(
            "access_token", "refresh_token", "oauth_client_id", "oauth_client_secret")));
    static final CredentialFieldAccessor<TodoCredentials> ACCESSOR = new Accessor();

    final SecretString accessToken;
    private final SecretString refreshToken;
    private final String clientId;
    private final SecretString clientSecret;

    /**
     * Construct private material for a Microsoft To Do connection.
     *
     * @param accessToken current access token, which may be empty before refresh
     * @param refreshToken rotating refresh token
     * @param clientId the Entra application client ID
     * @param clientSecret the Entra application secret
     */
    public TodoCredentials(SecretString accessToken, SecretString refreshToken,
            String clientId, SecretString clientSecret) {
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
    }

    static TodoCredentials fromMaterial(ObjectNode material, boolean shared) {
        Iterator<String> names = material.fieldNames();
        while (names.hasNext()) {
            String name = names.next();
            if (!FIELDS.contains(name))
                throw new IllegalArgumentException("Unexpected Microsoft To Do credential field");
        }
        TodoCredentials credentials = new TodoCredentials(
                new SecretString(text(material, "access_token")), new SecretString(text(material, "refresh_token")),
                text(material, "oauth_client_id"), new SecretString(text(material, "oauth_client_secret")));
        if (credentials.clientId.isEmpty() || credentials.accessToken.reveal().isEmpty()
                || !shared && (credentials.clientSecret.reveal().isEmpty() || credentials.refreshToken.reveal().isEmpty())) {
            throw new IllegalArgumentException("Incomplete Microsoft To Do stored credential fields");
        }
        return credentials;
    }

    ObjectNode toMaterial() {
        ObjectNode material = TodoClient.JSON.createObjectNode();
        for (String name : FIELDS) material.put(name, ACCESSOR.readCredentialField(this, name));
        return material;
    }

    boolean reflects(String value) {
        for (SecretString key : Arrays.asList(accessToken, refreshToken, clientSecret)) {
            String secret = key.reveal();
            if (!secret.isEmpty() && value.contains(secret)) return true;
        }
        return false;
    }

    private static String text(ObjectNode material, String name) {
        JsonNode value = material.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Microsoft To Do credential field");
        return value.textValue();
    }

    private static final class Accessor implements CredentialFieldAccessor<TodoCredentials> {
        @Override public Set<String> getCredentialFieldNames() {
            return FIELDS;
        }

        @Override public String readCredentialField(TodoCredentials credentials, String name) {
            switch (name) {
                case "access_token": return credentials.accessToken.reveal();
                case "refresh_token": return credentials.refreshToken.reveal();
                case "oauth_client_id": return credentials.clientId;
                case "oauth_client_secret": return credentials.clientSecret.reveal();
                default: throw new IllegalArgumentException("Unknown Microsoft To Do credential field");
            }
        }

        @Override public TodoCredentials withCredentialFields(TodoCredentials current, Map<String, String> fields) {
            return new TodoCredentials(
                    new SecretString(fields.getOrDefault("access_token", current.accessToken.reveal())),
                    new SecretString(fields.getOrDefault("refresh_token", current.refreshToken.reveal())),
                    fields.getOrDefault("oauth_client_id", current.clientId),
                    new SecretString(fields.getOrDefault("oauth_client_secret", current.clientSecret.reveal())));
        }

        @Override public String readAuthMethodId(TodoCredentials credentials) {
            return "";
        }
    }
}
