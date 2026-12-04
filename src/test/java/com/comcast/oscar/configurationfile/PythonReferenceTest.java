/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.configurationfile;

import static org.junit.jupiter.api.Assertions.*;

import com.comcast.oscar.dictionary.TlvDictionary;
import com.comcast.oscar.python.ConfigurationType;
import com.comcast.oscar.tlv.TlvBuilder;
import com.comcast.oscar.tlv.TlvVariableBinding;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Base64;
import java.util.HexFormat;
import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.jupiter.api.Test;

/** Independent, direct-Java vectors for Python tests; never invokes the Python adapter. */
class PythonReferenceTest {
  private static final String LAB_KEY = "SHAREDSECRET";

  @Test
  void generatesDirectJavaReferencesFromExistingProviders() throws Exception {
    JSONArray configurations = new JSONArray();
    for (var arguments : ConfigurationApiRoundTripTest.configurations().toList()) {
      Object[] args = arguments.get();
      int type = (Integer) args[1];
      String text = args[2] + " { " + args[4] + " }";
      configurations.put(reference((String) args[0], type, text, LAB_KEY));
    }
    assertEquals(12, configurations.length());
    JSONArray certificates = new JSONArray();
    for (var arguments : CvcApiRoundTripTest.certificates().toList()) {
      Object[] args = arguments.get();
      int length = (Integer) args[1];
      StringBuilder text =
          new StringBuilder(
              "Docsis { NetworkAccess 1; UpstreamServiceFlow { ServiceFlowReference 1;"
                  + " QualityOfServiceParameterSetType 07; } DownstreamServiceFlow {"
                  + " ServiceFlowReference 2; QualityOfServiceParameterSetType 07; }");
      for (int type : (int[]) args[2]) {
        String name =
            com.comcast.oscar.dictionary.TlvRegistry.forFamily("docsis")
                .find(java.util.List.of(type))
                .name();
        text.append(name)
            .append(" [")
            .append(HexFormat.ofDelimiter(":").formatHex(CvcApiRoundTripTest.payload(length, type)))
            .append("]; ");
      }
      certificates.put(
          reference(
              args[0] + " " + length,
              ConfigurationFileTypeConstants.DOCSIS_31_CONFIGURATION_TYPE,
              text.append("}").toString(),
              LAB_KEY));
    }
    assertEquals(56, certificates.length());
    JSONArray packetCable = new JSONArray();
    for (var arguments : PublicPacketCableRoundTripTest.fixtures().toList()) {
      Object[] args = arguments.get();
      int type = ((PacketCableVersion) args[0]).configurationFileType();
      String name = (String) args[1];
      byte[] binary = Files.readAllBytes(Path.of("src/test/resources/packetcable-public", name));
      assertEquals(
          args[3], HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(binary)));
      String text = export(binary, type);
      assertArrayEquals(binary, new ConfigurationFileImport(new StringBuilder(text)).toByteArray());
      packetCable.put(
          new JSONObject()
              .put("label", args[0] + " " + name)
              .put("type", wire(type))
              .put("text", text)
              .put("binary", Base64.getEncoder().encodeToString(binary))
              .put("sha256", args[3]));
    }
    JSONArray vendor = new JSONArray();
    for (int type : new int[] {4, 5}) {
      for (String hex :
          new String[] {
            "ca050203070101",
            "ca090207070101f2000700",
            "1803f201ab",
            "f201ab030101f200f201cd",
            "d903fa0100",
            "f2ff" + "ab".repeat(255),
            "2b0f08030005caf2080001020304050607",
            "2b0e08030005ca0101abf201cd0101ef",
            "2b080803fffffff201ab",
            "2b0b0803ffffff010400000001",
            "2b0708030005caf200",
            "2b0808030005caf201ab2b0808030005caf201cd",
            "180a2b0808030005caf201ab",
            "160a2b0808030005caf201ab"
          }) {
        if (type == 5 && (hex.startsWith("180a") || hex.startsWith("160a"))) {
          continue; // Same explicitly deferred D4 nested vendor scope as the existing Java suite.
        }
        byte[] binary = HexFormat.of().parseHex(hex);
        String text = export(binary, type);
        assertArrayEquals(
            binary, new ConfigurationFileImport(new StringBuilder(text)).toByteArray());
        vendor.put(
            new JSONObject()
                .put("label", wire(type) + " " + hex.substring(0, Math.min(20, hex.length())))
                .put("type", wire(type))
                .put("text", text)
                .put("binary", Base64.getEncoder().encodeToString(binary)));
      }
    }
    Path output = Path.of("target/python-reference/vectors.json");
    Files.createDirectories(output.getParent());
    Files.writeString(
        output,
        new JSONObject()
            .put("schema", 1)
            .put("key", LAB_KEY)
            .put("configurations", configurations)
            .put("certificates", certificates)
            .put("packetcable", packetCable)
            .put("vendor", vendor)
            .toString(2));
  }

  private static JSONObject reference(String label, int type, String text, String secret)
      throws Exception {
    var imported = new ConfigurationFileImport(new StringBuilder(text));
    var configuration = new ConfigurationFile(type, imported.getTlvBuilder(), secret);
    configuration.commit();
    byte[] binary = configuration.toByteArray();
    return new JSONObject()
        .put("label", label)
        .put("type", wire(type))
        .put("text", text)
        .put("binary", Base64.getEncoder().encodeToString(binary))
        .put("decoded", export(binary, type));
  }

  private static String export(byte[] binary, int type) throws Exception {
    var builder = new TlvBuilder();
    String dictionary =
        ConfigurationApiRoundTripTest.configurations()
            .map(argument -> argument.get())
            .filter(arguments -> ((Integer) arguments[1]) == type)
            .map(arguments -> (String) arguments[3])
            .findFirst()
            .orElseThrow();
    builder.add(
        new TlvVariableBinding(binary, new TlvDictionary(dictionary).getTopLevelByteLength()));
    var exporter = new ConfigurationFileExport(builder, type);
    exporter.setDotTextOIDOutputFormat(ConfigurationFileExport.DOTTED_OID_FORMAT);
    exporter.setTemplateBannerLevel(TemplateBannerLevel.DISABLE);
    return exporter.toPrettyPrint(false, true);
  }

  private static String wire(int type) throws Exception {
    for (ConfigurationType choice : ConfigurationType.values()) {
      // Inspect the explicit mapping to existing constants, never enum ordinals.
      var code = ConfigurationType.class.getDeclaredField("code");
      var name = ConfigurationType.class.getDeclaredField("wireName");
      code.setAccessible(true);
      name.setAccessible(true);
      if (code.getInt(choice) == type) {
        return (String) name.get(choice);
      }
    }
    throw new AssertionError("Missing configuration edition " + type);
  }
}
