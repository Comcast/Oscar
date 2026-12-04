/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.tlv;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class TlvVariableBindingOffsetTest {

  @Test
  void findsOffsetsPastOneByte() throws TlvException {
    byte[] buffer = new byte[304];
    buffer[0] = (byte) 0xFA;
    buffer[1] = (byte) 254;
    buffer[256] = (byte) 0xFB;
    buffer[257] = 42;
    buffer[300] = 0x22;
    buffer[301] = 2;
    buffer[302] = 0x01;
    buffer[303] = 0;

    int[] offsets = TlvVariableBinding.findTlvOffsets(buffer, new byte[] {0x22, 0x01}, 1);

    assertArrayEquals(new int[] {302}, offsets);
  }

  @Test
  void findsSmallOffsets() throws TlvException {
    byte[] buffer = {0x22, 0x02, 0x01, 0x00};

    int[] offsets = TlvVariableBinding.findTlvOffsets(buffer, new byte[] {0x22, 0x01}, 1);

    assertArrayEquals(new int[] {2}, offsets);
  }

  @Test
  void findsEveryMatchInEncounterOrderAcrossTheOneByteBoundary() throws TlvException {
    byte[] buffer = new byte[506];
    buffer[0] = 9;
    buffer[1] = (byte) 248;
    buffer[250] = 0x22;
    buffer[251] = (byte) 254;
    buffer[252] = 0x01;
    buffer[253] = 0;
    buffer[254] = 9;
    buffer[255] = (byte) 248;
    buffer[504] = 0x01;
    buffer[505] = 0;

    int[] offsets = TlvVariableBinding.findTlvOffsets(buffer, new byte[] {0x22, 0x01}, 1);

    assertArrayEquals(new int[] {252, 504}, offsets);
  }

  @Test
  void legacyEncodingKeepsSmallOffsetCompatibility() throws TlvException {
    byte[] buffer = {0x22, 0x02, 0x01, 0x00};

    byte[] encoded = TlvVariableBinding.findTLVIndex(buffer, new byte[] {0x22, 0x01}, 1);

    assertArrayEquals(new byte[] {2}, encoded);
  }

  @ParameterizedTest
  @ValueSource(ints = {0, 127, 128, 255, 256, 511, 512, 65535, 65536})
  void preservesExactOffsetsAndSkipsMatchingBytesInsideValues(int offset) throws TlvException {
    byte[] buffer = bufferWithTargetAt(offset);

    assertArrayEquals(
        new int[] {offset}, TlvVariableBinding.findTlvOffsets(buffer, new byte[] {0x22}, 1));
  }

  @ParameterizedTest
  @CsvSource({"255, ff", "256, 0100", "65535, ffff", "65536, 010000"})
  void legacyEncodingPreservesVariableWidthOffsets(int offset, String expectedHex)
      throws TlvException {
    assertArrayEquals(
        java.util.HexFormat.of().parseHex(expectedHex),
        TlvVariableBinding.findTLVIndex(bufferWithTargetAt(offset), new byte[] {0x22}, 1));
  }

  @Test
  void emptyAbsentAndShortInputsReturnNoOffsets() throws TlvException {
    assertArrayEquals(
        new int[0], TlvVariableBinding.findTlvOffsets(new byte[0], new byte[] {1}, 1));
    assertArrayEquals(
        new int[0], TlvVariableBinding.findTlvOffsets(new byte[] {1}, new byte[] {1}, 1));
    assertArrayEquals(
        new int[0], TlvVariableBinding.findTlvOffsets(new byte[] {9, 0}, new byte[] {1}, 1));
    assertArrayEquals(
        new int[0], TlvVariableBinding.findTlvOffsets(new byte[] {9, 0}, new byte[0], 1));
  }

  @Test
  void invalidArgumentsAreRejectedByBothEntryPoints() {
    assertThrows(
        TlvException.class, () -> TlvVariableBinding.findTlvOffsets(null, new byte[] {1}, 1));
    assertThrows(TlvException.class, () -> TlvVariableBinding.findTlvOffsets(new byte[0], null, 1));
    assertThrows(
        TlvException.class,
        () -> TlvVariableBinding.findTlvOffsets(new byte[0], new byte[] {1}, -1));
    assertThrows(
        TlvException.class, () -> TlvVariableBinding.findTLVIndex(null, new byte[] {1}, 1));
    assertThrows(TlvException.class, () -> TlvVariableBinding.findTLVIndex(new byte[0], null, 1));
    assertThrows(
        TlvException.class, () -> TlvVariableBinding.findTLVIndex(new byte[0], new byte[] {1}, -1));
  }

  private static byte[] bufferWithTargetAt(int offset) {
    byte[] buffer = new byte[offset + 3];
    int position = 0;
    if (offset % 2 != 0) {
      buffer[position++] = 9;
      buffer[position++] = 1;
      buffer[position++] = 0x22; // A matching type inside a value is not a TLV header.
    }
    while (position < offset) {
      buffer[position++] = 9;
      buffer[position++] = 0;
    }
    buffer[offset] = 0x22;
    buffer[offset + 1] = 1;
    buffer[offset + 2] = 7;
    return buffer;
  }
}
