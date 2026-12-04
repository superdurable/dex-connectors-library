// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import java.math.BigInteger;
import java.security.*;
import java.security.spec.RSAPrivateCrtKeySpec;
import java.util.Base64;

final class SyntheticMerchantKey {
  private SyntheticMerchantKey() {}

  static String pem() {
    BigInteger
        p =
            new BigInteger(
                "d95674ae10520f2c3911db6026b0560bcb4905661ed758db2c9873b90b90346dc4d32d5817098a69fa8d6d7514b3f14093557b094157ef717161952a361250ed",
                16),
        q =
            new BigInteger(
                "d3083c06a05a7a1b98925fc3a98fdf424eb4fbf129ed86cb8061a2350abc262d9e25daca9088729976640e043a2a92885319470e2e1c9abf4b23eeee3a410c43",
                16),
        e = BigInteger.valueOf(65537);
    BigInteger p1 = p.subtract(BigInteger.ONE),
        q1 = q.subtract(BigInteger.ONE),
        d = e.modInverse(p1.multiply(q1));
    try {
      byte[] der =
          KeyFactory.getInstance("RSA")
              .generatePrivate(
                  new RSAPrivateCrtKeySpec(
                      p.multiply(q), e, d, p, q, d.mod(p1), d.mod(q1), q.modInverse(p)))
              .getEncoded();
      return "-----BEGIN PRIVATE KEY-----\n"
          + Base64.getMimeEncoder().encodeToString(der)
          + "\n-----END PRIVATE KEY-----";
    } catch (GeneralSecurityException invalid) {
      throw new IllegalStateException(invalid);
    }
  }

  static String pkcs1Pem() {
    String base64 =
        pem().replace("-----BEGIN PRIVATE KEY-----", "").replace("-----END PRIVATE KEY-----", "");
    java.nio.ByteBuffer sequence =
        readValue(java.nio.ByteBuffer.wrap(Base64.getMimeDecoder().decode(base64)), 48);
    readValue(sequence, 2);
    readValue(sequence, 48);
    java.nio.ByteBuffer octets = readValue(sequence, 4);
    byte[] rsa = new byte[octets.remaining()];
    octets.get(rsa);
    return "-----BEGIN RSA PRIVATE KEY-----\n"
        + Base64.getMimeEncoder().encodeToString(rsa)
        + "\n-----END RSA PRIVATE KEY-----";
  }

  private static java.nio.ByteBuffer readValue(java.nio.ByteBuffer source, int tag) {
    if ((source.get() & 255) != tag)
      throw new IllegalArgumentException("Unexpected synthetic key encoding");
    int length = source.get() & 255;
    if (length >= 128) {
      int count = length & 127;
      length = 0;
      for (int i = 0; i < count; i++) length = (length << 8) | (source.get() & 255);
    }
    java.nio.ByteBuffer value = source.slice();
    value.limit(length);
    source.position(source.position() + length);
    return value;
  }
}
