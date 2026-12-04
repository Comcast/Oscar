/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import com.comcast.oscar.configurationfile.ConfigurationFile;
import com.comcast.oscar.configurationfile.ConfigurationFileExport;
import com.comcast.oscar.configurationfile.ConfigurationFileImport;
import com.comcast.oscar.configurationfile.TemplateBannerLevel;
import com.comcast.oscar.dictionary.TlvDictionary;
import com.comcast.oscar.tlv.TlvBuilder;
import com.comcast.oscar.tlv.TlvVariableBinding;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.OutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.Base64;
import java.util.Set;
import org.apache.logging.log4j.core.config.Configurator;
import org.apache.logging.log4j.core.config.NullConfiguration;
import org.json.JSONObject;

/** One-request, headless process adapter. Existing library and CLI consumers never enter it. */
public final class Bridge {
  private Bridge() {}

  /**
   * Reads one OSC1 request on stdin and writes exactly one bounded response on stdout.
   *
   * <p>Uses existing Java import/export/compiler owners. No configuration files are created.
   * Diagnostics are intentionally fixed and redacted; inherited console/logging output is disabled
   * only in this dedicated process. Secrets are accepted exclusively in the stdin frame.
   *
   * @param args must be empty; Java heap, cache location and timeout are supplied by the caller
   * @throws java.io.IOException if the process cannot write its response
   */
  public static void main(String[] args) throws java.io.IOException {
    var output = new DataOutputStream(System.out);
    System.setOut(new PrintStream(OutputStream.nullOutputStream()));
    System.setErr(new PrintStream(OutputStream.nullOutputStream()));
    int exit = 0;
    JSONObject result;
    try {
      Configurator.reconfigure(new NullConfiguration());
      if (args.length != 0) {
        throw new IllegalArgumentException("No process arguments accepted");
      }
      result = respond(Protocol.read(new DataInputStream(System.in)));
    } catch (BridgeFailure failure) {
      result = error(failure.category);
      exit = 1;
    } catch (Exception | LinkageError failure) {
      result = error("protocol");
      exit = 2;
    }
    Protocol.write(output, result);
    if (exit != 0) {
      System.exit(exit);
    }
  }

  static JSONObject respond(JSONObject request) throws Exception {
    if (!Set.of("operation", "config_type", "shared_secret", "data")
        .containsAll(request.keySet())) {
      throw new BridgeFailure("protocol");
    }
    String operation = request.getString("operation");
    if (operation.equals("types")) {
      JSONObject types = new JSONObject();
      for (ConfigurationType type : ConfigurationType.values()) {
        types.put(type.wireName, type.code);
      }
      return new JSONObject().put("status", "ok").put("types", types);
    }
    if (!operation.equals("encode") && !operation.equals("decode")) {
      throw new BridgeFailure("protocol");
    }
    ConfigurationType selected = null;
    try {
      if (!request.isNull("config_type")) {
        selected = ConfigurationType.fromWire(request.getString("config_type"));
      }
      if (selected == null && operation.equals("decode")) {
        throw new IllegalArgumentException("Binary edition is ambiguous");
      }
    } catch (IllegalArgumentException failure) {
      throw new BridgeFailure("configuration");
    }
    byte[] input = Base64.getDecoder().decode(request.getString("data"));
    if (input.length == 0 || input.length > Protocol.MAX_PAYLOAD_BYTES) {
      throw new BridgeFailure(operation);
    }
    byte[] result;
    try {
      if (operation.equals("encode")) {
        String text =
            StandardCharsets.UTF_8.newDecoder().decode(java.nio.ByteBuffer.wrap(input)).toString();
        var imported = new ConfigurationFileImport(new StringBuilder(text));
        ConfigurationType parsed = ConfigurationType.fromCode(imported.getConfigurationFileType());
        if (selected == null) {
          if (parsed.header.equals("Docsis") || parsed.header.equals("DPoE")) {
            throw new BridgeFailure("configuration");
          }
          selected = parsed;
        }
        if (!selected.header.equals(parsed.header)) {
          throw new BridgeFailure("configuration");
        }
        if (request.isNull("shared_secret")) {
          result = imported.toByteArray();
        } else {
          String secret = request.getString("shared_secret");
          if (secret.codePointCount(0, secret.length()) > Protocol.MAX_SECRET_CHARACTERS
              || !StandardCharsets.UTF_8.newEncoder().canEncode(secret)) {
            throw new BridgeFailure("configuration");
          }
          var file = new ConfigurationFile(selected.code, imported.getTlvBuilder(), secret);
          file.commit();
          result = file.toByteArray();
        }
      } else {
        var builder = new TlvBuilder();
        builder.add(
            new TlvVariableBinding(
                input, new TlvDictionary(selected.dictionary).getTopLevelByteLength()));
        var exporter = new ConfigurationFileExport(builder, selected.code);
        // DPoE's legacy exporter can filter unknown fields: reject loss rather than hiding it.
        if (selected.header.equals("DPoE")) {
          // DPoECompiler inherits DocsisCompiler's envelope, but the generic strip helper
          // treats DPoE codes as a no-op. Reuse the existing envelope operation only for
          // this loss comparison; actual configuration processing still selects DPoE.
          byte[] before =
              ConfigurationFile.stripFinalize(builder, ConfigurationType.DOCSIS_3_1.code)
                  .toByteArray();
          byte[] after =
              ConfigurationFile.stripFinalize(
                      exporter.getTlvBuilder(), ConfigurationType.DOCSIS_3_1.code)
                  .toByteArray();
          if (!Arrays.equals(before, after)) {
            throw new BridgeFailure("decode");
          }
        }
        exporter.setDotTextOIDOutputFormat(ConfigurationFileExport.DOTTED_OID_FORMAT);
        exporter.setTemplateBannerLevel(TemplateBannerLevel.DISABLE);
        result = exporter.toPrettyPrint(false, true).getBytes(StandardCharsets.UTF_8);
      }
    } catch (BridgeFailure failure) {
      throw failure;
    } catch (Exception | LinkageError failure) {
      throw new BridgeFailure(operation);
    }
    if (result.length > Protocol.MAX_PAYLOAD_BYTES) {
      throw new BridgeFailure(operation);
    }
    return new JSONObject()
        .put("status", "ok")
        .put("data", Base64.getEncoder().encodeToString(result));
  }

  private static JSONObject error(String category) {
    return new JSONObject()
        .put("status", "error")
        .put("category", category)
        .put("message", "OSCAR " + category + " request failed; input and diagnostics withheld");
  }

  private static final class BridgeFailure extends Exception {
    private static final long serialVersionUID = 1L;
    final String category;

    BridgeFailure(String category) {
      this.category = category;
    }
  }
}
