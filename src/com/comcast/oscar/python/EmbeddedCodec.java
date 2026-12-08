/*
 * Copyright 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.python;

import com.comcast.oscar.configurationfile.ConfigurationFile;
import com.comcast.oscar.configurationfile.ConfigurationFileExport;
import com.comcast.oscar.configurationfile.ConfigurationFileImport;
import com.comcast.oscar.configurationfile.TemplateBannerLevel;
import com.comcast.oscar.datatype.NumericRepresentation;
import com.comcast.oscar.dictionary.TlvDictionary;
import com.comcast.oscar.dictionary.TlvMetadata;
import com.comcast.oscar.netsnmp.NetSNMP;
import com.comcast.oscar.tlv.TlvBuilder;
import com.comcast.oscar.tlv.TlvVariableBinding;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import org.apache.logging.log4j.CloseableThreadContext;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.core.Filter;
import org.apache.logging.log4j.core.LoggerContext;
import org.apache.logging.log4j.core.config.Configuration;
import org.apache.logging.log4j.core.filter.ThreadContextMapFilter;
import org.apache.logging.log4j.core.util.KeyValuePair;

/**
 * Minimal embedded safety boundary for existing Java APIs, not another codec implementation. Calls
 * across all instances serialize mutable engine/cache state. Operation-thread diagnostics are
 * denied before formatting; other threads, streams and logger levels retain host behavior. Hosts
 * must not reconfigure logging or use mutable engine state concurrently outside this facade.
 */
public final class EmbeddedCodec {
  private static final Object ENGINE_LOCK = new Object();
  private static final String QUIET_KEY = "oscar.python.embedded.operation";
  private static final Filter QUIET_FILTER =
      ThreadContextMapFilter.createFilter(
          new KeyValuePair[] {new KeyValuePair(QUIET_KEY, "true")},
          "or",
          Filter.Result.DENY,
          Filter.Result.NEUTRAL);
  // Adapter allocation policies, not CableLabs format limits. Match the Python boundary.
  private static final int MAX_PAYLOAD_BYTES = 4 * 1024 * 1024;
  private static final int MAX_SECRET_CHARACTERS = 65536;

  /** Closed, sanitized failure kinds, independent of underlying exception message contents. */
  public enum FailureCategory {
    CONFIGURATION,
    ENCODE,
    DECODE,
    RUNTIME
  }

  /** Fixed redacted failure; deliberately retains no cause, input, compiler or shared secret. */
  public static final class Failure extends Exception {
    private static final long serialVersionUID = 1L;
    private final FailureCategory category;

    private Failure(FailureCategory category) {
      super(
          "OSCAR "
              + category.name().toLowerCase(java.util.Locale.ROOT)
              + " failed; input withheld");
      this.category = category;
    }

    /**
     * Returns the fixed failure kind for translation to a native Python exception.
     *
     * @return category only; no input or underlying Java diagnostic is exposed
     */
    public FailureCategory category() {
      return category;
    }
  }

  /**
   * Initializes the shared engine's private SNMP cache under scoped logging suppression.
   *
   * @throws Failure if cache setup or host logging compatibility cannot be established No
   *     configuration processing or secrets are retained by this stateless facade. The runtime must
   *     configure oscar.snmp.cache.path before OSCAR classes initialize.
   */
  public EmbeddedCodec() throws Failure {
    execute(
        FailureCategory.RUNTIME,
        () -> {
          String cache = System.getProperty("oscar.snmp.cache.path");
          if (cache == null || cache.isBlank()) {
            throw new Failure(FailureCategory.RUNTIME);
          }
          NetSNMP.toDottedOID("1.3.6.1.2.1.1.5.0");
          return null;
        });
  }

  /**
   * Returns the safety-facade contract revision, separate from the Maven release version.
   *
   * @return revision 1 for typed memory calls and operation-thread logging suppression
   */
  public static int contractVersion() {
    return 1;
  }

  /**
   * Imports text and optionally finalizes it through the existing Java compiler.
   *
   * @param text nonempty Unicode configuration, at most 4 MiB UTF-8; never repaired
   * @param selected explicit edition, or null only for a uniquely identifiable header
   * @param secret operation-local key; null imports raw bytes, a string requests commit
   * @return independently convertible Java binary bytes, retaining exact engine ordering
   * @throws Failure for bounded-input, edition ambiguity, parsing or compilation failure The
   *     operation is serialized, creates no configuration files, and retains no key.
   */
  public byte[] encode(String text, ConfigurationType selected, String secret) throws Failure {
    return execute(
        FailureCategory.ENCODE,
        () -> {
          if (text == null
              || !StandardCharsets.UTF_8.newEncoder().canEncode(text)
              || text.isEmpty()
              || text.getBytes(StandardCharsets.UTF_8).length > MAX_PAYLOAD_BYTES) {
            throw new Failure(FailureCategory.ENCODE);
          }
          if (secret != null
              && (secret.codePointCount(0, secret.length()) > MAX_SECRET_CHARACTERS
                  || !StandardCharsets.UTF_8.newEncoder().canEncode(secret))) {
            throw new Failure(FailureCategory.CONFIGURATION);
          }
          var imported = new ConfigurationFileImport(new StringBuilder(text));
          ConfigurationType parsed =
              ConfigurationType.fromCode(imported.getConfigurationFileType());
          ConfigurationType actual = selected;
          if (actual == null) {
            if (parsed.header.equals("Docsis") || parsed.header.equals("DPoE")) {
              throw new Failure(FailureCategory.CONFIGURATION);
            }
            actual = parsed;
          }
          if (!actual.header.equals(parsed.header)) {
            throw new Failure(FailureCategory.CONFIGURATION);
          }
          byte[] result;
          if (secret == null) {
            result = imported.toByteArray();
          } else {
            var file = new ConfigurationFile(actual.code, imported.getTlvBuilder(), secret);
            file.commit();
            result = file.toByteArray();
          }
          if (result.length > MAX_PAYLOAD_BYTES) {
            throw new Failure(FailureCategory.ENCODE);
          }
          return result;
        });
  }

  /**
   * Exports binary via the existing family dictionary, length widths and Java exporter.
   *
   * @param input nonempty immutable-by-contract bytes, at most the 4 MiB adapter policy
   * @param selected required explicit edition; binary headers do not identify editions
   * @return Java text with numeric dotted OIDs and no comments or template banner
   * @throws Failure for absent edition, truncation, unsupported data or potential DPoE loss Input
   *     is not mutated; complete binary parity tests include integrity and padding.
   */
  public String decode(byte[] input, ConfigurationType selected) throws Failure {
    return decode(input, selected, NumericRepresentation.DECIMAL);
  }

  /**
   * Export binary with an explicit numeric presentation through the same Java engine.
   *
   * @param input nonempty immutable-by-contract configuration bytes
   * @param selected required configuration edition
   * @param representation non-null numeric selector; decimal is the default; hexadecimal is
   *     explicit
   * @return reimportable text, with opaque and enum codecs unchanged
   * @throws Failure for invalid selectors, malformed input or engine failure; diagnostics redacted
   */
  public String decode(
      byte[] input, ConfigurationType selected, NumericRepresentation representation)
      throws Failure {
    return execute(
        FailureCategory.DECODE,
        () -> {
          if (selected == null || representation == null) {
            throw new Failure(FailureCategory.CONFIGURATION);
          }
          if (input == null || input.length == 0 || input.length > MAX_PAYLOAD_BYTES) {
            throw new Failure(FailureCategory.DECODE);
          }
          var builder = new TlvBuilder();
          builder.add(
              new TlvVariableBinding(
                  input, new TlvDictionary(selected.dictionary).getTopLevelByteLength()));
          var exporter = new ConfigurationFileExport(builder, selected.code);
          exporter.setNumericRepresentation(representation);
          if (selected.header.equals("DPoE")) {
            // Preserve the accepted predecessor's guard: compare parameter bytes after
            // existing DOCSIS-envelope stripping, never normalize the actual output bytes.
            byte[] before =
                ConfigurationFile.stripFinalize(builder, ConfigurationType.DOCSIS_3_1.code)
                    .toByteArray();
            byte[] after =
                ConfigurationFile.stripFinalize(
                        exporter.getTlvBuilder(), ConfigurationType.DOCSIS_3_1.code)
                    .toByteArray();
            if (!Arrays.equals(before, after)) {
              throw new Failure(FailureCategory.DECODE);
            }
          }
          exporter.setDotTextOIDOutputFormat(ConfigurationFileExport.DOTTED_OID_FORMAT);
          exporter.setTemplateBannerLevel(TemplateBannerLevel.DISABLE);
          String result = exporter.toPrettyPrint(false, true);
          if (result.getBytes(StandardCharsets.UTF_8).length > MAX_PAYLOAD_BYTES) {
            throw new Failure(FailureCategory.DECODE);
          }
          return result;
        });
  }

  /**
   * Discover immutable selected-edition metadata without copying path/range tables into consumers.
   *
   * @param selected required explicit edition, including edition-specific PacketCable filtering
   * @return complete catalog view; null displayFormat means no numeric editor
   * @throws Failure for an absent selector or incompatible catalog; diagnostics redacted
   */
  public List<TlvMetadata> definitions(ConfigurationType selected) throws Failure {
    return execute(
        FailureCategory.CONFIGURATION,
        () -> {
          if (selected == null) throw new Failure(FailureCategory.CONFIGURATION);
          return new TlvDictionary(selected.dictionary).metadata();
        });
  }

  @FunctionalInterface
  private interface EngineCall<T> {
    T run() throws Exception;
  }

  private static <T> T execute(FailureCategory category, EngineCall<T> operation) throws Failure {
    synchronized (ENGINE_LOCK) {
      if (!(LogManager.getContext(false) instanceof LoggerContext context)) {
        throw new Failure(FailureCategory.RUNTIME);
      }
      Configuration configuration = context.getConfiguration();
      // A host ACCEPT filter can bypass later filters. Fail rather than risk exposing input.
      if (configuration.getFilter() == null) {
        QUIET_FILTER.start();
        configuration.addFilter(QUIET_FILTER);
      } else if (configuration.getFilter() != QUIET_FILTER) {
        throw new Failure(FailureCategory.RUNTIME);
      }
      try {
        var quietContext = CloseableThreadContext.put(QUIET_KEY, "true");
        try {
          return operation.run();
        } finally {
          quietContext.close();
        }
      } catch (Failure failure) {
        throw failure;
      } catch (Exception | LinkageError failure) {
        throw new Failure(category);
      }
    }
  }
}
