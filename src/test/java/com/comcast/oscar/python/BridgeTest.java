/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import static org.junit.jupiter.api.Assertions.*;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import org.json.JSONObject;
import org.junit.jupiter.api.Test;

class BridgeTest {
  @Test
  void exposesAllExistingCodesWithoutOrdinals() throws Exception {
    JSONObject manifest =
        Bridge.respond(new JSONObject().put("operation", "types")).getJSONObject("types");
    assertEquals(12, manifest.length());
    assertEquals(300, manifest.getInt("dpog-1.0"));
    assertEquals(101, manifest.getInt("packetcable-1.5"));
    assertEquals(5, manifest.getInt("docsis-4.0"));
  }

  @Test
  void delegatesRawEncodingAndRejectsAmbiguousOrConflictingTypes() throws Exception {
    JSONObject request =
        new JSONObject()
            .put("operation", "encode")
            .put("config_type", "docsis-3.1")
            .put(
                "data",
                Base64.getEncoder()
                    .encodeToString(
                        "Docsis { NetworkAccess 1; }".getBytes(StandardCharsets.UTF_8)));
    assertEquals("AwEB", Bridge.respond(request).getString("data"));
    request.remove("config_type");
    assertThrows(Exception.class, () -> Bridge.respond(request));
    request.put("config_type", "dpog-1.0");
    assertThrows(Exception.class, () -> Bridge.respond(request));
  }

  @Test
  void framingRejectsTruncatedOversizedAndWrongVersionRequests() {
    for (byte[] bytes :
        new byte[][] {
          new byte[0],
          "NOPE\0\0\0\1x".getBytes(StandardCharsets.UTF_8),
          new byte[] {79, 83, 67, 49, 127, -1, -1, -1},
          new byte[] {79, 83, 67, 49, 0, 0, 0, 3, 123}
        }) {
      assertThrows(
          Exception.class,
          () -> Protocol.read(new DataInputStream(new ByteArrayInputStream(bytes))));
    }
  }
}
