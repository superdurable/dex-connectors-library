// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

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

/** Private credentials for delegated or app-only Microsoft Graph access. */
public final class OutlookCredentials {
    private static final Set<String> FIELDS = Collections.unmodifiableSet(new HashSet<>(Arrays.asList(
            "access_token", "refresh_token", "client_id", "client_secret", "tenant_id")));
    static final CredentialFieldAccessor<OutlookCredentials> ACCESSOR = new Accessor();

    final String authMethod;
    final SecretString accessToken;
    private final SecretString refreshToken;
    private final String clientId;
    private final SecretString clientSecret;
    final String tenantId;

    /**
     * Construct private material for a Outlook Mail connection.
     *
     * @param authMethod manifest authorization method
     * @param accessToken current access token, which may be empty before refresh
     * @param refreshToken delegated refresh token, or empty for app-only access
     * @param clientId the Entra application client ID
     * @param clientSecret the Entra application secret
     * @param tenantId Entra tenant ID or verified domain for app-only access
     */
    public OutlookCredentials(String authMethod, SecretString accessToken, SecretString refreshToken,
            String clientId, SecretString clientSecret, String tenantId) {
        this.authMethod = Objects.requireNonNull(authMethod);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.tenantId = Objects.requireNonNull(tenantId);
    }

    static OutlookCredentials fromMaterial(ObjectNode material, String fallbackMethod) {
        Iterator<String> names = material.fieldNames();
        while (names.hasNext()) {
            String name = names.next();
            if (!FIELDS.contains(name) && !"auth_method".equals(name))
                throw new IllegalArgumentException("Unexpected Outlook Mail credential field");
        }
        String method = text(material, "auth_method");
        if (!method.isEmpty() && !fallbackMethod.isEmpty() && !method.equals(fallbackMethod))
            throw new IllegalArgumentException("Stored Outlook Mail authorization method differs from the connection");
        return new OutlookCredentials(method.isEmpty() ? fallbackMethod : method,
                new SecretString(text(material, "access_token")), new SecretString(text(material, "refresh_token")),
                text(material, "client_id"), new SecretString(text(material, "client_secret")),
                text(material, "tenant_id"));
    }

    ObjectNode toMaterial() {
        ObjectNode material = MessageResults.JSON.createObjectNode().put("auth_method", authMethod);
        for (String name : FIELDS) material.put(name, ACCESSOR.readCredentialField(this, name));
        return material;
    }

    private static String text(ObjectNode material, String name) {
        JsonNode value = material.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Outlook Mail credential field");
        return value.textValue();
    }

    private static final class Accessor implements CredentialFieldAccessor<OutlookCredentials> {
        @Override public Set<String> getCredentialFieldNames() {
            return FIELDS;
        }

        @Override public String readCredentialField(OutlookCredentials credentials, String name) {
            switch (name) {
                case "access_token": return credentials.accessToken.reveal();
                case "refresh_token": return credentials.refreshToken.reveal();
                case "client_id": return credentials.clientId;
                case "client_secret": return credentials.clientSecret.reveal();
                case "tenant_id": return credentials.tenantId;
                default: throw new IllegalArgumentException("Unknown Outlook Mail credential field");
            }
        }

        @Override public OutlookCredentials withCredentialFields(OutlookCredentials current, Map<String, String> fields) {
            return new OutlookCredentials(current.authMethod,
                    new SecretString(fields.getOrDefault("access_token", current.accessToken.reveal())),
                    new SecretString(fields.getOrDefault("refresh_token", current.refreshToken.reveal())),
                    fields.getOrDefault("client_id", current.clientId),
                    new SecretString(fields.getOrDefault("client_secret", current.clientSecret.reveal())),
                    fields.getOrDefault("tenant_id", current.tenantId));
        }

        @Override public String readAuthMethodId(OutlookCredentials credentials) {
            return credentials.authMethod;
        }
    }
}
