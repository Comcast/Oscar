/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.api;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.cli.commands.Decompile;
import com.comcast.oscar.compiler.DocsisMicVerifier;
import com.comcast.oscar.configurationfile.*;
import com.comcast.oscar.datatype.NumericRepresentation;
import com.comcast.oscar.dictionary.TlvDictionary;
import com.comcast.oscar.dictionary.TlvRegistry;
import com.comcast.oscar.python.ConfigurationType;
import com.comcast.oscar.python.EmbeddedCodec;
import com.comcast.oscar.tlv.TlvBuilder;
import com.comcast.oscar.tlv.TlvDisassemble;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HexFormat;
import java.util.List;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

/** Complete customer sequence, presentation contracts, metadata and independent MIC checks. */
class Tlv41ApiTest {
  @TempDir Path temporary;
  private String previousCachePath;
  private static final String KEY = "public-lab-key";
  private static final String SUITE_CACHE_PATH = System.getProperty("oscar.snmp.cache.path");
  // Independently calculated TLV headers, widths and ordered payloads, not production-generated.
  private static final String CUSTOMER =
      "2924010A02042114A0C00102001E02160102003C020420C8558003041AD274800404005B8D80"
          + "2924010A0102000F02041AD27480021202041AD27480030420C855800404005B8D800302001E";

  /** Capture the caller's JVM startup configuration before any embedded-codec override. */
  @BeforeEach
  void captureCacheConfiguration() {
    previousCachePath = System.getProperty("oscar.snmp.cache.path");
  }

  /** Restore global state on successful and failed test exits before temporary paths disappear. */
  @AfterEach
  void restoreCacheConfiguration() {
    if (previousCachePath == null) {
      System.clearProperty("oscar.snmp.cache.path");
    } else {
      System.setProperty("oscar.snmp.cache.path", previousCachePath);
    }
  }

  /** Catch a cache override leak even when no other test class runs afterward. */
  @AfterAll
  static void leavesStartupCacheConfigurationUnchanged() {
    assertEquals(SUITE_CACHE_PATH, System.getProperty("oscar.snmp.cache.path"));
  }

  private EmbeddedCodec codec() throws Exception {
    System.setProperty("oscar.snmp.cache.path", temporary.resolve("oids.json").toString());
    return new EmbeddedCodec();
  }

  private static String fixture(String name, ConfigurationType edition) throws Exception {
    return Files.readString(Path.of("src/test/resources/tlv41/" + name + ".txt"))
        .replace("Docsis {", edition == ConfigurationType.DOCSIS_4_0 ? "Docsis-4.0 {" : "Docsis {");
  }

  @ParameterizedTest
  @EnumSource(
      value = ConfigurationType.class,
      names = {"DOCSIS_3_1", "DOCSIS_4_0"})
  void customerFourWayMemoryRoundtripsRetainExactWireBoundaries(ConfigurationType edition)
      throws Exception {
    var codec = codec();
    byte[] expected = HexFormat.of().parseHex(CUSTOMER);
    for (String input : List.of("customer-decimal", "customer-hex")) {
      byte[] original = codec.encode(fixture(input, edition), edition, null);
      assertArrayEquals(expected, original);
      for (var mode : NumericRepresentation.values()) {
        byte[] current = original.clone();
        for (int pass = 0; pass < 2; pass++) {
          String text = codec.decode(current, edition, mode);
          assertEquals(
              mode == NumericRepresentation.HEXADECIMAL,
              text.contains("SingleDownstreamChannelFrequency ["));
          assertEquals(2, text.split("DownstreamChannelList \\{", -1).length - 1);
          if (mode == NumericRepresentation.DECIMAL) {
            assertTrue(text.contains("SingleDownstreamChannelFrequency 555000000"));
            assertTrue(text.indexOf("550000000") < text.indexOf("450000000"));
          }
          current = codec.encode(text, edition, null);
          assertArrayEquals(expected, current);
        }
        assertArrayEquals(expected, original);
      }
      assertEquals(
          codec.decode(original, edition, NumericRepresentation.DECIMAL),
          codec.decode(original, edition));
    }
  }

  @ParameterizedTest
  @EnumSource(
      value = ConfigurationType.class,
      names = {"DOCSIS_3_1", "DOCSIS_4_0"})
  void everyLeafExportsNumericMeaningAndOpaqueAndEnumsStayUnchanged(ConfigurationType edition)
      throws Exception {
    var codec = codec();
    String header = edition == ConfigurationType.DOCSIS_4_0 ? "Docsis-4.0" : "Docsis";
    var registry =
        TlvRegistry.forFamily(edition == ConfigurationType.DOCSIS_4_0 ? "docsis40" : "docsis");
    for (var item : codec.definitions(edition)) {
      var format = item.displayFormat();
      if (format == null) continue;
      var d = item.definition();
      String body = d.name() + " " + format.maximum() + ";";
      var path = d.parent();
      while (!path.isEmpty()) {
        var parent = registry.find(path);
        body = parent.name() + " { " + body + " }";
        path = parent.parent();
      }
      byte[] encoded = codec.encode(header + " { " + body + " }", edition, null);
      String decimal = codec.decode(encoded, edition, NumericRepresentation.DECIMAL);
      assertTrue(decimal.contains(d.name() + " " + format.maximum() + ";"), decimal);
      assertArrayEquals(encoded, codec.encode(decimal, edition, null));
      assertFalse(codec.decode(encoded, edition).contains("decimal:"));
    }
    String text =
        header
            + " { UnknownTLV 242 \"0001ABFF\"; DownstreamChannelList { SingleDownstreamChannel {"
            + " SingleDownstreamChannelFrequency [1AD27480]; SingleDownstreamChannelType 1; } } }";
    byte[] encoded = codec.encode(text, edition, null);
    String decimal = codec.decode(encoded, edition, NumericRepresentation.DECIMAL);
    assertTrue(decimal.contains("SingleDownstreamChannelType 1;"));
    assertTrue(decimal.contains("UnknownTLV 242 \"00:01:ab:ff\";"));
    assertArrayEquals(encoded, codec.encode(decimal, edition, null));
    assertEquals(
        7,
        codec.definitions(edition).stream()
            .filter(m -> m.displayFormat() != null && m.definition().path().getFirst() == 41)
            .count());
  }

  @ParameterizedTest
  @EnumSource(
      value = ConfigurationType.class,
      names = {"DOCSIS_3_1", "DOCSIS_4_0"})
  void equivalentSignedInputsHaveIdenticalCompleteBytesAndIndependentMics(ConfigurationType edition)
      throws Exception {
    var codec = codec();
    String basic =
        edition == ConfigurationType.DOCSIS_4_0
            ? "NetworkAccess 1; UpstreamServiceFlow { ServiceFlowReference 1001;"
                + " QosParameterSetType 7; } DownstreamServiceFlow { ServiceFlowReference 2001;"
                + " QosParameterSetType 7; }"
            : "NetworkAccess 1; UpstreamServiceFlow { ServiceFlowReference 1001;"
                + " QualityOfServiceParameterSetType 07; } DownstreamServiceFlow {"
                + " ServiceFlowReference 2001; QualityOfServiceParameterSetType 07; }";
    byte[] expected = null;
    for (String input : List.of("customer-decimal", "customer-hex")) {
      String text = fixture(input, edition).replaceFirst("\\{", "{ " + basic);
      byte[] binary = codec.encode(text, edition, KEY);
      if (expected == null) expected = binary.clone();
      assertArrayEquals(expected, binary);
      var check =
          DocsisMicVerifier.verify(
              binary,
              edition == ConfigurationType.DOCSIS_4_0
                  ? DocsisMicVerifier.Profile.DOCSIS_40
                  : DocsisMicVerifier.Profile.DOCSIS_31,
              KEY.getBytes(StandardCharsets.US_ASCII));
      assertEquals(DocsisMicVerifier.Status.MATCH, check.cm());
      assertEquals(DocsisMicVerifier.Status.MATCH, check.cmts());
      for (var mode : NumericRepresentation.values()) {
        assertArrayEquals(binary, codec.encode(codec.decode(binary, edition, mode), edition, KEY));
      }
    }
  }

  @Test
  void exportOptionsRetainTypedStateAndRejectNull() throws Exception {
    var builder = new TlvBuilder();
    builder.add(new com.comcast.oscar.utilities.HexString(HexFormat.of().parseHex(CUSTOMER)));
    var exporter =
        new ConfigurationFileExport(
            builder, ConfigurationFileTypeConstants.DOCSIS_31_CONFIGURATION_TYPE);
    assertEquals(NumericRepresentation.DECIMAL, exporter.getNumericRepresentation());
    assertThrows(NullPointerException.class, () -> exporter.setNumericRepresentation(null));
    exporter.setNumericRepresentation(NumericRepresentation.DECIMAL);
    assertTrue(
        exporter.toPrettyPrint(false, true).contains("SingleDownstreamChannelFrequency 555000000"));
    assertEquals(NumericRepresentation.DECIMAL, exporter.getNumericRepresentation());
    assertEquals(
        NumericRepresentation.DECIMAL,
        new Decompile(new String[] {"decimal", "s"}).numericRepresentation());
    assertEquals(NumericRepresentation.DECIMAL, new Decompile(null).numericRepresentation());
    var codec = codec();
    assertThrows(
        EmbeddedCodec.Failure.class,
        () -> codec.decode(builder.toByteArray(), ConfigurationType.DOCSIS_3_1, null));
    assertThrows(EmbeddedCodec.Failure.class, () -> codec.definitions(null));
  }

  @Test
  void directDisassemblerPreservesRepeatedRootInstances() throws Exception {
    var builder = new TlvBuilder();
    builder.add(new com.comcast.oscar.utilities.HexString(HexFormat.of().parseHex(CUSTOMER)));
    var entries =
        new TlvDisassemble(builder, TlvDictionary.DOCSIS_DICTIONARY_TABLE_NAME).getTlvDictionary();
    assertEquals(2, entries.length());
    assertArrayEquals(
        HexFormat.of().parseHex(CUSTOMER),
        new com.comcast.oscar.tlv.TlvAssembler(entries).toByteArray());
  }

  @ParameterizedTest
  @EnumSource(
      value = ConfigurationType.class,
      names = {"DOCSIS_3_1", "DOCSIS_4_0"})
  void mixedRepeatedRangesChannelsAndDefaultsRetainAllThreeRoots(ConfigurationType edition)
      throws Exception {
    var codec = codec();
    String header = edition == ConfigurationType.DOCSIS_4_0 ? "Docsis-4.0" : "Docsis";
    String body =
        "DownstreamChannelList { DownstreamFrequencyRange { DownstreamFrequencyRangeStart"
            + " [1AD27480]; DownstreamFrequencyRangeEnd [20C85580];"
            + " DownstreamFrequencyRangeStepSize [000F4240]; } SingleDownstreamChannel {"
            + " SingleDownstreamChannelFrequency [1AD27480]; } DefaultScanning [001E];"
            + " DownstreamFrequencyRange { DownstreamFrequencyRangeStart [20C85580];"
            + " DownstreamFrequencyRangeEnd [1AD27480]; DownstreamFrequencyRangeStepSize"
            + " [005B8D80]; } SingleDownstreamChannel { SingleDownstreamChannelFrequency"
            + " [20C85580]; } DefaultScanning [000F]; }";
    byte[] expected =
        HexFormat.of()
            .parseHex(
                ("2940021202041AD27480030420C855800404000F4240010602041AD274800302001E0212020420C8558003041AD274800404005B8D800106020420C855800302000F")
                    .repeat(3));
    byte[] original = codec.encode(header + " { " + body.repeat(3) + " }", edition, null);
    assertArrayEquals(expected, original);
    for (var mode : NumericRepresentation.values()) {
      String decoded = codec.decode(original, edition, mode);
      assertEquals(3, decoded.split("DownstreamChannelList \\{", -1).length - 1);
      assertEquals(6, decoded.split("DownstreamFrequencyRange \\{", -1).length - 1);
      assertArrayEquals(expected, codec.encode(decoded, edition, null));
    }
  }

  @Test
  void publishedExamplesMatchRegressionFixturesAndRoundtrip() throws Exception {
    var codec = codec();
    for (String version : List.of("3.1", "4.0")) {
      var edition =
          version.equals("3.1") ? ConfigurationType.DOCSIS_3_1 : ConfigurationType.DOCSIS_4_0;
      var directory = Path.of("examples/docsis", version, "tlv41");
      for (String kind : List.of("single", "multiple", "repeated-defaults")) {
        String decimal = Files.readString(directory.resolve(kind + "-decimal.txt"));
        String hex = Files.readString(directory.resolve(kind + "-hex.txt"));
        byte[] expected = codec.encode(hex, edition, null);
        assertArrayEquals(expected, codec.encode(decimal, edition, null));
        for (var mode : NumericRepresentation.values())
          assertArrayEquals(
              expected, codec.encode(codec.decode(expected, edition, mode), edition, null));
        if (kind.equals("multiple")) {
          assertEquals(fixture("customer-decimal", edition), decimal);
          assertEquals(fixture("customer-hex", edition), hex);
        }
      }
    }
  }

  @Test
  void actualCliSelectsHexAndDefaultsToDecimal() throws Exception {
    Path input = temporary.resolve("synthetic.cfg");
    Files.write(
        input,
        HexFormat.of()
            .parseHex(
                Files.readString(Path.of("src/test/resources/tlv41/binary-first.hex")).strip()));
    for (boolean decimal : List.of(false, true)) {
      Path output = temporary.resolve(decimal ? "decimal.txt" : "hex.txt");
      var command =
          new java.util.ArrayList<>(
              List.of(
                  Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                  "-Xmx256m",
                  "-Doscar.snmp.cache.path=" + temporary.resolve("cli-cache.json"),
                  "-cp",
                  System.getProperty("java.class.path"),
                  "com.comcast.oscar.cli.Main",
                  "-s",
                  "d",
                  "3.1",
                  "-i",
                  input.toString(),
                  "-d"));
      if (!decimal) command.add("hex");
      command.add("s");
      Process process =
          new ProcessBuilder(command)
              .redirectErrorStream(true)
              .redirectOutput(output.toFile())
              .start();
      try {
        assertTrue(
            process.waitFor(30, java.util.concurrent.TimeUnit.SECONDS), "CLI exceeded test budget");
        assertEquals(0, process.exitValue(), Files.readString(output));
        String text = Files.readString(output);
        assertEquals(!decimal, text.contains("DownstreamFrequencyRangeStart ["), text);
        if (decimal) assertTrue(text.contains("DownstreamFrequencyRangeStart 450000000;"), text);
      } finally {
        if (process.isAlive()) {
          process.destroyForcibly();
          process.waitFor();
        }
      }
    }
  }
}
