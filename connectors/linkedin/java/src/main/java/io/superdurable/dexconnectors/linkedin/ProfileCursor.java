// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.*;

final class ProfileCursor {
  private static final ObjectMapper JSON =
      new ObjectMapper()
          .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
          .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
          .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
          .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES);
  private final ProfileClaims profile;
  private final String hash;
  private final long sequence;

  private ProfileCursor(ProfileClaims profile, String hash, long sequence) {
    this.profile = profile;
    this.hash = hash;
    this.sequence = sequence;
  }

  static ProfileCursor seed(ProfileClaims profile) {
    return new ProfileCursor(profile, hash(profile), 0);
  }

  static ProfileCursor parse(String token) throws InvalidCursor {
    try {
      JsonNode root = JSON.readTree(token);
      if (root == null || !root.isObject()) throw new InvalidCursor();
      ObjectNode fields = JSON.createObjectNode();
      root.fields()
          .forEachRemaining(e -> fields.set(e.getKey().toLowerCase(Locale.ROOT), e.getValue()));
      JsonNode version = fields.path("version"),
          subject = fields.path("subject"),
          hash = fields.path("hash"),
          seq = fields.get("sequence");
      if (!version.isIntegralNumber()
          || !version.canConvertToInt()
          || version.intValue() != 1
          || !subject.isTextual()
          || subject.textValue().isEmpty()
          || !hash.isTextual()
          || hash.textValue().isEmpty()
          || (seq != null && !seq.isNull() && (!seq.isIntegralNumber() || !seq.canConvertToLong())))
        throw new InvalidCursor();
      ProfileClaims profile = JSON.treeToValue(fields.path("profile"), ProfileClaims.class);
      if (profile == null || !subject.textValue().equals(profile.subject))
        throw new InvalidCursor();
      return new ProfileCursor(profile, hash.textValue(), seq == null ? 0 : seq.longValue());
    } catch (IOException | RuntimeException malformed) {
      throw new InvalidCursor();
    }
  }

  String token() {
    ObjectNode data =
        GoCompatibleJson.newObject()
            .put("version", 1)
            .put("subject", profile.subject)
            .put("hash", hash);
    if (sequence != 0) data.put("sequence", sequence);
    data.set("profile", JSON.valueToTree(profile));
    return new String(GoCompatibleJson.encode(data), StandardCharsets.UTF_8);
  }

  Observation observe(ProfileClaims current, OffsetDateTime observedAt) throws InvalidCursor {
    if (!profile.subject.equals(current.subject)) throw new InvalidCursor();
    String nextHash = hash(current);
    if (nextHash.equals(hash))
      return new Observation(new ProfileCursor(current, hash, sequence), null);
    String identity =
        String.join("\u0000", current.subject, hash, nextHash, Long.toString(sequence));
    ObjectNode before = tracked(profile), after = tracked(current);
    List<String> changed = new ArrayList<>();
    before
        .fieldNames()
        .forEachRemaining(
            name -> {
              if (!before.get(name).equals(after.get(name)))
                changed.add(name.equals("picture") ? "pictureUrl" : name);
            });
    TriggerEvent<ProfileChangedEvent> event =
        new TriggerEvent<>(
            "linkedin-profile-" + digest(identity.getBytes(StandardCharsets.UTF_8)),
            observedAt.withOffsetSameInstant(ZoneOffset.UTC),
            new ProfileChangedEvent(current.subject, profile, current, changed));
    return new Observation(new ProfileCursor(current, nextHash, sequence + 1), event);
  }

  static String hash(ProfileClaims profile) {
    return digest(GoCompatibleJson.encode(tracked(profile)));
  }

  private static String digest(byte[] bytes) {
    return GoCompatibleJson.sha256Hex(bytes).substring(0, 32);
  }

  private static ObjectNode tracked(ProfileClaims p) {
    String picture = p.pictureUrl.split("#", 2)[0];
    int query = picture.indexOf('?');
    if (query >= 0 && query + 1 < picture.length()) picture = picture.substring(0, query);
    return GoCompatibleJson.newObject()
        .put("name", p.name)
        .put("givenName", p.givenName)
        .put("familyName", p.familyName)
        .put("email", p.email)
        .put("emailVerified", p.emailVerified)
        .put("picture", picture)
        .put("locale", p.locale);
  }

  static final class Observation {
    final ProfileCursor cursor;
    final TriggerEvent<ProfileChangedEvent> event;

    Observation(ProfileCursor cursor, TriggerEvent<ProfileChangedEvent> event) {
      this.cursor = cursor;
      this.event = event;
    }
  }

  static final class InvalidCursor extends Exception {
    private static final long serialVersionUID = 1L;
  }
}
