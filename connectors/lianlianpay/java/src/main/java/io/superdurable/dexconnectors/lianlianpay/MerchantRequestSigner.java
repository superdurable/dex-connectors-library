// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.security.spec.PKCS8EncodedKeySpec;
import java.util.Base64;
import java.util.regex.*;

final class MerchantRequestSigner {
  private static final Pattern PEM =
      Pattern.compile(
          "-----BEGIN (RSA PRIVATE KEY|PRIVATE KEY)-----\\s*([A-Za-z0-9+/=\\s]+?)\\s*-----END"
              + " \\1-----");

  private MerchantRequestSigner() {}

  static String sign(String pem, byte[] body) throws GeneralSecurityException {
    if (pem.getBytes(StandardCharsets.UTF_8).length > 16384)
      throw new InvalidKeyException("Private key is too large");
    Matcher key = PEM.matcher(pem.trim());
    if (!key.matches()) throw new InvalidKeyException("Invalid RSA private key");
    byte[] der = Base64.getDecoder().decode(key.group(2).replaceAll("\\s", ""));
    if (key.group(1).startsWith("RSA ")) der = wrapPkcs1(der);
    PrivateKey privateKey =
        KeyFactory.getInstance("RSA").generatePrivate(new PKCS8EncodedKeySpec(der));
    byte[] first = MessageDigest.getInstance("MD5").digest(body);
    StringBuilder hex = new StringBuilder(32);
    for (byte b : first)
      hex.append(Character.forDigit((b & 255) >>> 4, 16)).append(Character.forDigit(b & 15, 16));
    Signature signature = Signature.getInstance("MD5withRSA");
    signature.initSign(privateKey);
    signature.update(hex.toString().getBytes(StandardCharsets.US_ASCII));
    return Base64.getEncoder().encodeToString(signature.sign());
  }

  private static byte[] wrapPkcs1(byte[] key) {
    // Java accepts PKCS#8, whose privateKey octet string contains the original PKCS#1 sequence.
    byte[] versionAndAlgorithm = {
      2, 1, 0, 48, 13, 6, 9, 42, (byte) 134, 72, (byte) 134, (byte) 247, 13, 1, 1, 1, 5, 0
    };
    byte[] octets = derValue(4, key);
    ByteArrayOutputStream sequence = new ByteArrayOutputStream();
    sequence.write(versionAndAlgorithm, 0, versionAndAlgorithm.length);
    sequence.write(octets, 0, octets.length);
    return derValue(48, sequence.toByteArray());
  }

  private static byte[] derValue(int tag, byte[] contents) {
    ByteArrayOutputStream encoded = new ByteArrayOutputStream();
    encoded.write(tag);
    if (contents.length < 128) encoded.write(contents.length);
    else {
      int octets = (32 - Integer.numberOfLeadingZeros(contents.length) + 7) / 8;
      encoded.write(128 | octets);
      for (int i = octets - 1; i >= 0; i--) encoded.write(contents.length >>> (8 * i));
    }
    encoded.write(contents, 0, contents.length);
    return encoded.toByteArray();
  }
}
