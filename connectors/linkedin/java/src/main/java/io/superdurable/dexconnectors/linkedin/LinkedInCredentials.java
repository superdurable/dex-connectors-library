// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.util.*;

/** Immutable LinkedIn credential material for static or coordinated project providers. */
public final class LinkedInCredentials {
  private final String clientId;
  private final SecretString clientSecret;
  final SecretString accessToken;
  private final SecretString refreshToken;

  /**
   * Bind optional OAuth application and refresh credentials together with the current access token.
   */
  public LinkedInCredentials(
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
  public static RefreshingProjectCredentialProvider<LinkedInCredentials> fromProject(
      LoadedProject project, String connectionName) {
    return new RefreshingProjectCredentialProvider<>(
        project.getConnections(),
        new ConnectionKey("linkedin", connectionName),
        LinkedInCredentials::decode,
        LinkedInCredentials::encode,
        LinkedInCredentials::decode);
  }

  private static ObjectNode encode(LinkedInCredentials keys) {
    ObjectNode result = LinkedInClient.JSON.createObjectNode();
    for (String name : FIELDS.getCredentialFieldNames())
      result.put(name, FIELDS.readCredentialField(keys, name));
    return result;
  }

  private static LinkedInCredentials decode(ObjectNode material) {
    material
        .fields()
        .forEachRemaining(
            field -> {
              if (!FIELDS.getCredentialFieldNames().contains(field.getKey())
                  || !(field.getValue().isTextual() || field.getValue().isNull()))
                throw new IllegalArgumentException("Invalid LinkedIn credential field");
            });
    String id = material.path("oauth_client_id").asText(""),
        secret = material.path("oauth_client_secret").asText(""),
        token = material.path("access_token").asText("");
    if (token.isEmpty()) throw new IllegalArgumentException("Incomplete LinkedIn credential");
    return new LinkedInCredentials(
        id,
        new SecretString(secret),
        new SecretString(token),
        new SecretString(material.path("refresh_token").asText("")));
  }

  static final CredentialFieldAccessor<LinkedInCredentials> FIELDS =
      new CredentialFieldAccessor<LinkedInCredentials>() {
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

        public String readCredentialField(LinkedInCredentials keys, String field) {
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

        public LinkedInCredentials withCredentialFields(
            LinkedInCredentials keys, Map<String, String> replacements) {
          return new LinkedInCredentials(
              replacements.getOrDefault("oauth_client_id", keys.clientId),
              new SecretString(
                  replacements.getOrDefault("oauth_client_secret", keys.clientSecret.reveal())),
              new SecretString(
                  replacements.getOrDefault("access_token", keys.accessToken.reveal())),
              new SecretString(
                  replacements.getOrDefault("refresh_token", keys.refreshToken.reveal())));
        }

        public String readAuthMethodId(LinkedInCredentials keys) {
          return null;
        }
      };
}
