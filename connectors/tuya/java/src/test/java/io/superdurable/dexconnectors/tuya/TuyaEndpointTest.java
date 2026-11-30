// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class TuyaEndpointTest {
  @Test
  void restrictsCredentialDestinationsAndBodyLimitBeforeAnyRequest() {
    for (String invalid :
        new String[] {
          "https://openapi.tuyaus.com.example.org",
          "https://openapi.tuyaus.com/path",
          "http://openapi.tuyaus.com"
        }) {
      assertThrows(IllegalArgumentException.class, () -> bind(invalid, 1));
    }
    assertThrows(
        IllegalArgumentException.class, () -> bind("https://openapi.tuyaus.com", (16L << 20) + 1));
    assertDoesNotThrow(() -> bind("https://openapi-weaz.tuyaeu.com", 16L << 20));
  }

  private static TuyaClient bind(String endpoint, long limit) {
    return new TuyaClient(
        endpoint,
        call -> {
          throw new AssertionError();
        },
        request -> {
          throw new AssertionError();
        },
        limit);
  }
}
