// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import org.junit.jupiter.api.Test;

class ProfileCursorTest {
  private final ObjectMapper json = new ObjectMapper();

  private JsonNode fixture() throws Exception {
    try (java.io.InputStream stream = getClass().getResourceAsStream("/linkedin-profile-go.json")) {
      return json.readTree(stream);
    }
  }

  @Test
  void decodesRawGoRecordedUserInfo() throws Exception {
    for (JsonNode row : fixture().required("claims")) {
      byte[] bytes = java.util.Base64.getDecoder().decode(row.required("body").asText());
      String outcome = row.required("outcome").asText();
      if (outcome.equals("invalid")) {
        assertThrows(java.io.IOException.class, () -> UserInfoClaims.decode(bytes));
        continue;
      }
      ProfileClaims result = UserInfoClaims.decode(bytes);
      if (outcome.equals("noSubject")) {
        assertNull(result);
        continue;
      }
      assertEquals(
          json.readTree(row.required("profile").asText()),
          json.valueToTree(result),
          row.required("body").asText());
    }
  }

  @Test
  void hashesAllGoRecordedProfiles() throws Exception {
    for (JsonNode row : fixture().required("claims")) {
      if (row.has("profile"))
        assertEquals(
            row.required("hash").asText(),
            ProfileCursor.hash(
                json.readValue(row.required("profile").asText(), ProfileClaims.class)));
    }
  }
}
