/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.configurationfile;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.compiler.DocsisMicVerifier;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.Test;

/** Independent direct-Java fixture generation and JCA digest verification, without JPype. */
class BinaryFirstFixtureTest {
  private static final String KEY = "public-lab-key";
  private static final Path DIRECTORY = Path.of("src/test/resources/tlv41");

  @Test
  void directReferenceMatchesCommittedSyntheticBytesAndIndependentDigests() throws Exception {
    byte[] expected =
        HexFormat.of().parseHex(Files.readString(DIRECTORY.resolve("binary-first.hex")).strip());
    var imported =
        new ConfigurationFileImport(
            new StringBuilder(Files.readString(DIRECTORY.resolve("binary-first.txt"))));
    var file =
        new ConfigurationFile(
            ConfigurationFileTypeConstants.DOCSIS_31_CONFIGURATION_TYPE,
            imported.getTlvBuilder(),
            KEY);
    file.commit();
    assertArrayEquals(expected, file.toByteArray());
    var records = records(expected);
    assertEquals(
        List.of(3, 18, 1, 24, 25, 29, 53, 53, 55, 202, 242, 41, 6, 7),
        records.stream().map(b -> Byte.toUnsignedInt(b[0])).toList());
    assertArrayEquals(
        HexFormat.of().parseHex("291B02190102000A02041AD2748003041C40AA800404005B8D80050101"),
        records.get(11));
    var parameters = new ByteArrayOutputStream();
    records.subList(0, 12).forEach(parameters::writeBytes);
    byte[] cm = MessageDigest.getInstance("MD5").digest(parameters.toByteArray());
    assertArrayEquals(cm, Arrays.copyOfRange(records.get(12), 2, 18));
    var selected = new ByteArrayOutputStream();
    for (int index : new int[] {2, 0, 12, 1, 3, 4, 5}) selected.writeBytes(records.get(index));
    var mac = Mac.getInstance("HmacMD5");
    mac.init(new SecretKeySpec(KEY.getBytes(StandardCharsets.US_ASCII), "HmacMD5"));
    assertArrayEquals(
        mac.doFinal(selected.toByteArray()), Arrays.copyOfRange(records.get(13), 2, 18));
    var check =
        DocsisMicVerifier.verify(
            expected, DocsisMicVerifier.Profile.DOCSIS_31, KEY.getBytes(StandardCharsets.US_ASCII));
    // The catalog-based verifier deliberately cannot infer an unknown root's
    // length contract. The independent one-octet lab walk and JCA checks above
    // verify both digests without expanding that production verifier's scope.
    assertEquals(DocsisMicVerifier.Status.CANNOT_VERIFY, check.cm());
    assertEquals(DocsisMicVerifier.Status.CANNOT_VERIFY, check.cmts());
    assertEquals(0, expected.length % 4);
    // Regeneration output stays ignored. Updating committed expectations requires review.
    Path output = Path.of("target/python-reference/binary-first.hex");
    Files.createDirectories(output.getParent());
    Files.writeString(output, HexFormat.of().withUpperCase().formatHex(file.toByteArray()) + "\n");
  }

  /**
   * Walk original one-octet root framing independently of production parsers and digest selectors.
   */
  private static List<byte[]> records(byte[] binary) {
    var records = new ArrayList<byte[]>();
    int offset = 0;
    while (offset < binary.length && Byte.toUnsignedInt(binary[offset]) != 255) {
      assertTrue(offset + 2 <= binary.length);
      int end = offset + 2 + Byte.toUnsignedInt(binary[offset + 1]);
      assertTrue(end <= binary.length);
      records.add(Arrays.copyOfRange(binary, offset, end));
      offset = end;
    }
    assertTrue(offset < binary.length);
    assertEquals(255, Byte.toUnsignedInt(binary[offset++]));
    while (offset < binary.length) assertEquals(0, binary[offset++]);
    return records;
  }
}
