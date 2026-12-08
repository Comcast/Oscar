/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.dictionary;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.configurationfile.ConfigurationFileExport;
import com.comcast.oscar.configurationfile.ConfigurationFileImport;
import com.comcast.oscar.configurationfile.ConfigurationFileTypeConstants;
import com.comcast.oscar.tlv.TlvAssembler;
import java.util.HexFormat;
import org.json.JSONArray;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/** Independent integer storage and native decimal roundtrips across all frequency catalogs. */
class FrequencyIntegerTest {
  @ParameterizedTest
  @ValueSource(strings = {"docsis", "docsis40", "dpoe"})
  void everyFrequencyLeafUsesIntegerAndDeclaredWidth(String family) {
    var registry = TlvRegistry.forFamily(family);
    int type =
        family.equals("docsis40")
            ? ConfigurationFileTypeConstants.DOCSIS_40_CONFIGURATION_TYPE
            : family.equals("dpoe")
                ? ConfigurationFileTypeConstants.DPOE_20_CONFIGURATION_TYPE
                : ConfigurationFileTypeConstants.DOCSIS_31_CONFIGURATION_TYPE;
    String header =
        family.equals("docsis40") ? "Docsis-4.0" : family.equals("dpoe") ? "DPoE" : "Docsis";
    int frequencies = 0;
    for (var metadata : registry.metadata()) {
      var definition = metadata.definition();
      if (!definition.name().toLowerCase(java.util.Locale.ROOT).contains("freq")
          || !registry.children(definition.path()).isEmpty()) continue;
      frequencies++;
      assertEquals("integer", definition.codec(), definition.path().toString());
      int width = definition.lengthMax();
      if (definition.lengthMin() != width || width != 2 && width != 4) continue;
      String[][] vectors =
          width == 2
              ? new String[][] {{"0", "0000"}, {"256", "0100"}, {"65535", "FFFF"}}
              : new String[][] {
                {"0", "00000000"},
                {"256", "00000100"},
                {"450000000", "1AD27480"},
                {"4294967295", "FFFFFFFF"}
              };
      for (String[] vector : vectors) {
        var leaf = registry.template(definition.path()).put(Dictionary.VALUE, vector[0]);
        byte[] expected =
            HexFormat.of()
                .parseHex(String.format("%02X%02X", definition.type(), width) + vector[1]);
        assertArrayEquals(expected, new TlvAssembler(new JSONArray().put(leaf)).toByteArray());
        String body = definition.name() + " " + vector[0] + ";";
        var path = definition.parent();
        while (!path.isEmpty()) {
          var parent = registry.find(path);
          body = parent.name() + " { " + body + " }";
          path = parent.parent();
        }
        var imported = new ConfigurationFileImport(new StringBuilder(header + " { " + body + " }"));
        String text =
            new ConfigurationFileExport(imported.getTlvBuilder(), type).toPrettyPrint(false, true);
        assertTrue(text.contains(definition.name() + " " + vector[0] + ";"), text);
        assertArrayEquals(
            imported.toByteArray(),
            new ConfigurationFileImport(new StringBuilder(text)).toByteArray());
      }
    }
    assertTrue(frequencies > 0);
  }
}
