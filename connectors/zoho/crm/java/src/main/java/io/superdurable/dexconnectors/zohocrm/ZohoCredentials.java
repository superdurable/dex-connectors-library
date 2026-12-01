// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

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

/** Credentials for one Zoho CRM data center. */
public final class ZohoCredentials {
    private static final Set<String> FIELDS = Collections.unmodifiableSet(new HashSet<>(Arrays.asList(
            "access_token", "refresh_token", "oauth_client_id", "oauth_client_secret", "api_domain")));
    static final CredentialFieldAccessor<ZohoCredentials> ACCESSOR = new Accessor();

    final String authMethod;
    final SecretString accessToken;
    private final SecretString refreshToken;
    private final String clientId;
    private final SecretString clientSecret;
    final String apiDomain;

    /**
     * Construct private material for a Zoho CRM connection.
     *
     * @param authMethod data center's manifest authorization method
     * @param accessToken current access token, which may be empty before refresh
     * @param refreshToken reusable refresh token
     * @param clientId the OAuth application client ID
     * @param clientSecret the OAuth application secret
     * @param apiDomain provider-returned API root, or blank until refreshed
     */
    public ZohoCredentials(String authMethod, SecretString accessToken, SecretString refreshToken,
            String clientId, SecretString clientSecret, String apiDomain) {
        this.authMethod = Objects.requireNonNull(authMethod);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.apiDomain = Objects.requireNonNull(apiDomain);
    }

    static ZohoCredentials fromMaterial(ObjectNode material, String fallbackMethod) {
        Iterator<String> names = material.fieldNames();
        while (names.hasNext()) {
            String name = names.next();
            if (!FIELDS.contains(name) && !"auth_method".equals(name))
                throw new IllegalArgumentException("Unexpected Zoho CRM credential field");
        }
        String method = text(material, "auth_method");
        if (!method.isEmpty() && !fallbackMethod.isEmpty() && !method.equals(fallbackMethod))
            throw new IllegalArgumentException("Stored Zoho CRM authorization method differs from the connection");
        return new ZohoCredentials(method.isEmpty() ? fallbackMethod : method,
                new SecretString(text(material, "access_token")), new SecretString(text(material, "refresh_token")),
                text(material, "oauth_client_id"), new SecretString(text(material, "oauth_client_secret")),
                text(material, "api_domain"));
    }

    ObjectNode toMaterial() {
        ObjectNode material = RecordResults.JSON.createObjectNode().put("auth_method", authMethod);
        for (String name : FIELDS) material.put(name, ACCESSOR.readCredentialField(this, name));
        return material;
    }

    private static String text(ObjectNode material, String name) {
        JsonNode value = material.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid Zoho CRM credential field");
        return value.textValue();
    }

    private static final class Accessor implements CredentialFieldAccessor<ZohoCredentials> {
        @Override public Set<String> getCredentialFieldNames() {
            return FIELDS;
        }

        @Override public String readCredentialField(ZohoCredentials credentials, String name) {
            switch (name) {
                case "access_token": return credentials.accessToken.reveal();
                case "refresh_token": return credentials.refreshToken.reveal();
                case "oauth_client_id": return credentials.clientId;
                case "oauth_client_secret": return credentials.clientSecret.reveal();
                case "api_domain": return credentials.apiDomain;
                default: throw new IllegalArgumentException("Unknown Zoho CRM credential field");
            }
        }

        @Override public ZohoCredentials withCredentialFields(ZohoCredentials current, Map<String, String> fields) {
            return new ZohoCredentials(current.authMethod,
                    new SecretString(fields.getOrDefault("access_token", current.accessToken.reveal())),
                    new SecretString(fields.getOrDefault("refresh_token", current.refreshToken.reveal())),
                    fields.getOrDefault("oauth_client_id", current.clientId),
                    new SecretString(fields.getOrDefault("oauth_client_secret", current.clientSecret.reveal())),
                    fields.getOrDefault("api_domain", current.apiDomain));
        }

        @Override public String readAuthMethodId(ZohoCredentials credentials) {
            return credentials.authMethod;
        }
    }
}
