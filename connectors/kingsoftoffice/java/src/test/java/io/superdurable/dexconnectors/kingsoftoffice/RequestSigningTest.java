// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dexconnectors.sdk.SecretString;
import org.junit.jupiter.api.Test;

class RequestSigningTest {
  @Test
  void matchesPublishedKso1Vector() {
    assertEquals(
        "KSO-1 AK123456:ce8df66877175e5198c8ea1362ffddf82e4941c6f25a4ca205a1ad09d0faaf03",
        ListFolderFilesQuery.signature(
            new WpsCredentials("AK123456", new SecretString("sk098765")),
            "/v7/test?key=value",
            "Mon, 02 Jan 2006 15:04:05 GMT"));
  }

  @Test
  void distinguishesEscapedPathAndQueryCharacters() {
    assertEquals("a+$&=:@%2A%2C%3B%25~", ListFolderFilesQuery.escape("a+$&=:@*,;%~", true));
    assertEquals(
        "a%2B%24%26%3D%3A%40%2A%2C%3B%25~", ListFolderFilesQuery.escape("a+$&=:@*,;%~", false));
  }
}
