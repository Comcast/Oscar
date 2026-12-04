/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

/** Bounded version-one transport framing, independent of configuration byte encodings. */
final class Protocol {
  // Application intake/allocation policies, not normative configuration size limits.
  static final int MAX_FRAME_BYTES = 8 * 1024 * 1024;
  static final int MAX_PAYLOAD_BYTES = 4 * 1024 * 1024;
  static final int MAX_SECRET_CHARACTERS = 65536;
  static final int MAGIC =
      0x4f534331; // ASCII OSC1: protocol version, independent of OSCAR version.

  private Protocol() {}

  static JSONObject read(DataInputStream input) throws IOException {
    if (input.readInt() != MAGIC) {
      throw new IOException("Protocol version mismatch");
    }
    int length = input.readInt();
    if (length <= 0 || length > MAX_FRAME_BYTES) {
      throw new IOException("Frame limit exceeded");
    }
    byte[] bytes = input.readNBytes(length);
    if (bytes.length != length || input.read() != -1) {
      throw new IOException("Invalid frame length");
    }
    return new JSONObject(
        StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString());
  }

  static void write(DataOutputStream output, JSONObject response) throws IOException {
    byte[] bytes = response.toString().getBytes(StandardCharsets.UTF_8);
    if (bytes.length > MAX_FRAME_BYTES) {
      throw new IOException("Response limit exceeded");
    }
    output.writeInt(MAGIC);
    output.writeInt(bytes.length);
    output.write(bytes);
    output.flush();
  }
}
