/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.tlv;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.configurationfile.ConfigurationFileImport;
import com.comcast.oscar.utilities.HexString;
import org.junit.jupiter.api.Test;

/** Binary and per-parent regression cases for the ordered downstream scanning list. */
class DownstreamChannelListTest {
  private static byte[] encode(String header, String contents) {
    return new ConfigurationFileImport(new StringBuilder(header + " { " + contents + " }"))
        .toByteArray();
  }

  @Test
  void docsis40AllowsRepeatedParentsAndTheirIndependentSingletonLeaves() {
    assertArrayEquals(
        HexString.parseHex("2910010602041AD274800106020420C85580"),
        encode(
            "Docsis-4.0",
            "DownstreamChannelList { SingleDownstreamChannel { SingleDownstreamChannelFrequency"
                + " [1AD27480]; } SingleDownstreamChannel { SingleDownstreamChannelFrequency"
                + " [20C85580]; } }"));
  }

  @Test
  void rejectsRepeatedSingletonWithinTheSameParent() {
    assertThrows(
        IllegalArgumentException.class,
        () ->
            encode(
                "Docsis",
                "DownstreamChannelList { SingleDownstreamChannel { SingleDownstreamChannelFrequency"
                    + " [1AD27480]; SingleDownstreamChannelFrequency [20C85580]; } }"));
  }

  @Test
  void rejectsIncorrectNumericHexWidthInsteadOfWritingIt() {
    assertThrows(
        IllegalArgumentException.class,
        () -> encode("Docsis", "DownstreamChannelList { DefaultScanning [000001]; }"));
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void everyNumericLeafMatchesIndependentFixedWidthVectors(String header) {
    String[][] fields = {
      {"SingleDownstreamChannel", "SingleDownstreamChannelTimeout", "01", "01", "2"},
      {"SingleDownstreamChannel", "SingleDownstreamChannelFrequency", "01", "02", "4"},
      {"DownstreamFrequencyRange", "DownstreamFrequencyRangeTimeout", "02", "01", "2"},
      {"DownstreamFrequencyRange", "DownstreamFrequencyRangeStart", "02", "02", "4"},
      {"DownstreamFrequencyRange", "DownstreamFrequencyRangeEnd", "02", "03", "4"},
      {"DownstreamFrequencyRange", "DownstreamFrequencyRangeStepSize", "02", "04", "4"},
      {"", "DefaultScanning", "", "03", "2"}
    };
    String[][] vectors = {
      {"2", "0", "0000"},
      {"2", "1", "0001"},
      {"2", "30", "001E"},
      {"2", "256", "0100"},
      {"2", "65535", "FFFF"},
      {"4", "0", "00000000"},
      {"4", "1", "00000001"},
      {"4", "256", "00000100"},
      {"4", "6000000", "005B8D80"},
      {"4", "450000000", "1AD27480"},
      {"4", "550000000", "20C85580"},
      {"4", "2147483648", "80000000"},
      {"4", "4294967295", "FFFFFFFF"}
    };
    for (String[] field : fields) {
      for (String[] vector : vectors) {
        if (!field[4].equals(vector[0])) continue;
        String leafHex = field[3] + (field[4].equals("2") ? "02" : "04") + vector[2];
        String expected =
            field[0].isEmpty()
                ? "2904" + leafHex
                : field[4].equals("2")
                    ? "2906" + field[2] + "04" + leafHex
                    : "2908" + field[2] + "06" + leafHex;
        String hex = field[1] + " [" + vector[2] + "];";
        String decimal = field[1] + " decimal:" + vector[1] + ";";
        if (!field[0].isEmpty()) {
          hex = field[0] + " { " + hex + " }";
          decimal = field[0] + " { " + decimal + " }";
        }
        byte[] bytes = HexString.parseHex(expected);
        assertArrayEquals(bytes, encode(header, "DownstreamChannelList { " + hex + " }"), hex);
        assertArrayEquals(
            bytes, encode(header, "DownstreamChannelList { " + decimal + " }"), decimal);
        assertArrayEquals(
            bytes,
            encode(header, "DownstreamChannelList { " + decimal.replace("decimal:", "") + " }"));
      }
      String overflow = field[4].equals("2") ? "65536" : "4294967296";
      for (String invalid :
          new String[] {"decimal:-1", "decimal:" + overflow, "decimal:", "\"\"", "[00]", "GGGG"}) {
        String statement = field[1] + " " + invalid + ";";
        String body = field[0].isEmpty() ? statement : field[0] + " { " + statement + " }";
        var failure =
            assertThrows(
                IllegalArgumentException.class,
                () -> encode(header, "DownstreamChannelList { " + body + " }"));
        assertTrue(failure.getMessage().contains(field[1]));
        assertTrue(failure.getMessage().contains("TLV 41."));
      }
    }
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void invalidValuesHaveFieldAndPathDiagnostics(String header) {
    for (String value :
        new String[] {
          "decimal:",
          "decimal:-1",
          "decimal:+1",
          "decimal:65536",
          "decimal:1.5",
          "decimal:0x10",
          "decimal:abc",
          "\"\"",
          "GGGG",
          "\"[000]\"",
          "\"[000001]\""
        }) {
      var failure =
          assertThrows(
              IllegalArgumentException.class,
              () -> encode(header, "DownstreamChannelList { DefaultScanning " + value + "; }"),
              value);
      assertTrue(failure.getMessage().contains("DefaultScanning"), failure.toString());
      assertTrue(failure.getMessage().contains("41.3"), failure.toString());
    }
    var overflow =
        assertThrows(
            IllegalArgumentException.class,
            () ->
                encode(
                    header,
                    "DownstreamChannelList { SingleDownstreamChannel {"
                        + " SingleDownstreamChannelFrequency decimal:4294967296; } }"));
    assertTrue(overflow.getMessage().contains("41.1.2"));
    assertArrayEquals(
        HexString.parseHex("290403020030"),
        encode(header, "DownstreamChannelList { DefaultScanning [0030]; }"));
    assertArrayEquals(
        HexString.parseHex("29040302001E"),
        encode(header, "DownstreamChannelList { DefaultScanning decimal:00030; }"));
    assertThrows(IllegalArgumentException.class, () -> encode(header, "NetworkAccess decimal:1;"));
    assertThrows(
        IllegalArgumentException.class,
        () ->
            encode(
                header,
                "DownstreamChannelList { SingleDownstreamChannel { SingleDownstreamChannelType"
                    + " decimal:1; } }"));
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void alignmentDependsOnThisParentsExplicitScqamSelector(String header) {
    String frequency = "SingleDownstreamChannelFrequency decimal:450000001; ";
    assertDoesNotThrow(
        () ->
            encode(
                header, "DownstreamChannelList { SingleDownstreamChannel { " + frequency + " } }"));
    assertDoesNotThrow(
        () ->
            encode(
                header,
                "DownstreamChannelList { SingleDownstreamChannel { "
                    + frequency
                    + "SingleDownstreamChannelType 0; } }"));
    for (String attrs :
        new String[] {
          frequency + "SingleDownstreamChannelType 1;",
          "SingleDownstreamChannelType 1; " + frequency
        }) {
      var failure =
          assertThrows(
              IllegalArgumentException.class,
              () ->
                  encode(
                      header,
                      "DownstreamChannelList { SingleDownstreamChannel { " + attrs + " } }"));
      assertTrue(failure.getMessage().contains("62500"));
    }
    assertDoesNotThrow(
        () ->
            encode(
                header,
                "DownstreamChannelList { SingleDownstreamChannel { SingleDownstreamChannelFrequency"
                    + " decimal:450000000; SingleDownstreamChannelType 1; } SingleDownstreamChannel"
                    + " { "
                    + frequency
                    + "SingleDownstreamChannelType 0; } }"));
    for (String end : new String[] {"550000000", "400000000"}) {
      assertDoesNotThrow(
          () ->
              encode(
                  header,
                  "DownstreamChannelList { DownstreamFrequencyRange { DownstreamFrequencyRangeStart"
                      + " decimal:450000000; DownstreamFrequencyRangeEnd decimal:"
                      + end
                      + "; DownstreamFrequencyRangeStepSize decimal:62500;"
                      + " DownstreamFrequencyRangeChannelType 1; } }"));
    }
    for (String field :
        new String[] {"DownstreamFrequencyRangeStart", "DownstreamFrequencyRangeEnd"}) {
      var failure =
          assertThrows(
              IllegalArgumentException.class,
              () ->
                  encode(
                      header,
                      "DownstreamChannelList { DownstreamFrequencyRange { "
                          + field
                          + " decimal:450000001; DownstreamFrequencyRangeChannelType 1; } }"));
      assertTrue(failure.getMessage().contains(field));
    }
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void repeatedDefaultsAndRootsRetainExactSequenceAndBoundaries(String header) {
    String root =
        "DownstreamChannelList { DefaultScanning decimal:1; DefaultScanning decimal:30;"
            + " DefaultScanning decimal:256; } ";
    String expected = "290C030200010302001E03020100";
    for (int count : new int[] {1, 2, 3, 5}) {
      assertArrayEquals(
          HexString.parseHex(expected.repeat(count)), encode(header, root.repeat(count)));
    }
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void enforcesWireCapacityWithoutMistakingSixteenForAnAbsoluteMaximum(String header) {
    String single =
        "SingleDownstreamChannel { SingleDownstreamChannelTimeout decimal:30;"
            + " SingleDownstreamChannelFrequency decimal:450000000; SingleDownstreamChannelType 1;"
            + " }";
    byte[] encoded = encode(header, "DownstreamChannelList { " + single.repeat(17) + " }");
    assertEquals(257, encoded.length);
    assertEquals(255, Byte.toUnsignedInt(encoded[1]));
    assertArrayEquals(
        HexString.parseHex("010D0102001E02041AD27480030101".repeat(17)),
        java.util.Arrays.copyOfRange(encoded, 2, encoded.length));
    assertThrows(
        IllegalArgumentException.class,
        () ->
            encode(
                header,
                "DownstreamChannelList { " + "DefaultScanning decimal:1;".repeat(64) + " }"));
    assertNull(
        encode(
            header,
            "DownstreamChannelList { SingleDownstreamChannel { SingleDownstreamChannelTimeout; }"
                + " }"));
  }

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(strings = {"Docsis", "Docsis-4.0"})
  void rejectsEqualEndpointsOutsideTheApprovedDescendingExtension(String header) {
    assertThrows(
        IllegalArgumentException.class,
        () ->
            encode(
                header,
                "DownstreamChannelList { DownstreamFrequencyRange { DownstreamFrequencyRangeStart"
                    + " decimal:450000000; DownstreamFrequencyRangeEnd decimal:450000000;"
                    + " DownstreamFrequencyRangeStepSize decimal:62500; } }"));
  }

  @Test
  void integerCodecUsesDecimalForBareDigitsAndDeclaredWidth() {
    assertArrayEquals(
        HexString.parseHex("29040302001E"),
        encode("Docsis", "DownstreamChannelList { DefaultScanning 0030; }"));
    assertArrayEquals(
        HexString.parseHex("290403020030"),
        encode("Docsis", "DownstreamChannelList { DefaultScanning [0030]; }"));
  }
}
