/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.netsnmp.NetSNMP;
import java.nio.file.Path;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.ThreadContext;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class EmbeddedCodecTest {
  @TempDir Path temporary;

  @Test
  void embeddedNumericOidsNeverProbeHostSnmpTool() {
    String previous = System.getProperty("oscar.python.embedded");
    try {
      System.setProperty("oscar.python.embedded", "true");
      assertFalse(NetSNMP.isSnmptranslateInstalled());
      assertEquals("1.3.6.1.2.1.140.1.2.11.0", NetSNMP.toDottedOID("1.3.6.1.2.1.140.1.2.11.0"));
    } finally {
      if (previous == null) {
        System.clearProperty("oscar.python.embedded");
      } else {
        System.setProperty("oscar.python.embedded", previous);
      }
    }
  }

  @Test
  void delegatesExistingRawMemoryApisAndPreservesInput() throws Exception {
    String previous = System.getProperty("oscar.snmp.cache.path");
    try {
      System.setProperty("oscar.snmp.cache.path", temporary.resolve("oids.json").toString());
      var codec = new EmbeddedCodec();
      byte[] expected = {3, 1, 1};
      byte[] result =
          codec.encode("Docsis { NetworkAccess 1; }", ConfigurationType.DOCSIS_3_1, null);
      assertArrayEquals(expected, result);
      assertTrue(codec.decode(result, ConfigurationType.DOCSIS_3_1).contains("NetworkAccess 1;"));
      assertArrayEquals(expected, result);
      assertNull(ThreadContext.get("oscar.python.embedded.operation"));
    } finally {
      restore(previous);
    }
  }

  @Test
  void typedFailuresContainNoUnderlyingInputAndRestoreHostContext() throws Exception {
    String previous = System.getProperty("oscar.snmp.cache.path");
    var output = System.out;
    var errors = System.err;
    var level = LogManager.getRootLogger().getLevel();
    ThreadContext.put("host-context", "preserve");
    try {
      System.setProperty("oscar.snmp.cache.path", temporary.resolve("oids.json").toString());
      var codec = new EmbeddedCodec();
      var failure =
          assertThrows(
              EmbeddedCodec.Failure.class,
              () ->
                  codec.encode(
                      "Docsis { PRIVATECONFIG }", ConfigurationType.DOCSIS_3_1, "PRIVATEKEY"));
      assertEquals(EmbeddedCodec.FailureCategory.ENCODE, failure.category());
      assertFalse(failure.getMessage().contains("PRIVATE"));
      assertNull(failure.getCause());
      assertEquals("preserve", ThreadContext.get("host-context"));
      assertNull(ThreadContext.get("oscar.python.embedded.operation"));
      assertSame(output, System.out);
      assertSame(errors, System.err);
      assertEquals(level, LogManager.getRootLogger().getLevel());
    } finally {
      restore(previous);
      ThreadContext.remove("host-context");
    }
  }

  @Test
  void rejectsAmbiguityAndRetainsAllOriginalEditionCodes() throws Exception {
    String previous = System.getProperty("oscar.snmp.cache.path");
    try {
      System.setProperty("oscar.snmp.cache.path", temporary.resolve("oids.json").toString());
      var codec = new EmbeddedCodec();
      var failure =
          assertThrows(
              EmbeddedCodec.Failure.class,
              () -> codec.encode("Docsis { NetworkAccess 1; }", null, null));
      assertEquals(EmbeddedCodec.FailureCategory.CONFIGURATION, failure.category());
      assertEquals(12, ConfigurationType.values().length);
      assertEquals(300, ConfigurationType.DPOG_1_0.code());
      assertEquals("docsis-4.0", ConfigurationType.DOCSIS_4_0.wireName());
      assertEquals(1, EmbeddedCodec.contractVersion());
    } finally {
      restore(previous);
    }
  }

  private static void restore(String previous) {
    if (previous == null) {
      System.clearProperty("oscar.snmp.cache.path");
    } else {
      System.setProperty("oscar.snmp.cache.path", previous);
    }
  }
}
