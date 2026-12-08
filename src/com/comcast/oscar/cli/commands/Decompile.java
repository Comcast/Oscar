/*
 * Copyright 2015 - 2026 Comcast Cable Communications Management, LLC
 * SPDX-License-Identifier: Apache-2.0
 */
package com.comcast.oscar.cli.commands;

import com.comcast.oscar.datatype.NumericRepresentation;
import org.apache.commons.cli.Option;
import org.apache.commons.cli.OptionBuilder;

/** Options for existing binary text export, including numeric presentation. */
public class Decompile {

  private final String[] args;

  /**
   * Retain the parsed optional decompile arguments.
   *
   * @param args optional export selectors, or null for legacy defaults
   */
  public Decompile(String[] args) {
    this.args = args;
    checkVerbose();
    checkDotted();
  }

  /**
   * Describe existing decompile arguments and the optional numeric hexadecimal selector.
   *
   * @return CLI option with optional presentation arguments
   */
  public static final Option OptionParameters() {
    OptionBuilder.withArgName("v{erbose}> <d{otted}> <s{uppress}> <decimal|hex");
    OptionBuilder.hasArgs();
    OptionBuilder.hasOptionalArgs();
    OptionBuilder.withValueSeparator(' ');
    OptionBuilder.withLongOpt("decompile");
    OptionBuilder.withDescription(
        "Decompile binary to text. Option v for full TLV display. Option d for dotted notation."
            + " Option s suppresses comments. Numeric output defaults to decimal; option hex"
            + " selects bracketed hexadecimal.");
    return OptionBuilder.create("d");
  }

  /**
   * Return whether valueless definitions should be included.
   *
   * @return true when the corresponding export option is present
   */
  public boolean checkVerbose() {
    if (this.args != null) {
      for (String string : this.args) {
        if (string.equalsIgnoreCase("v") || string.equalsIgnoreCase("verbose")) {
          return true;
        }
      }
    }

    return false;
  }

  /**
   * Return whether dotted SNMP OID notation is requested.
   *
   * @return true when the corresponding export option is present
   */
  public boolean checkDotted() {
    if (this.args != null) {
      for (String string : this.args) {
        if (string.equalsIgnoreCase("d") || string.equalsIgnoreCase("dotted")) {
          return true;
        }
      }
    }

    return false;
  }

  /**
   * Return whether TLV comments should be suppressed.
   *
   * @return true when the corresponding export option is present
   */
  public boolean checkSuppressed() {
    if (this.args != null) {
      for (String string : this.args) {
        if (string.equalsIgnoreCase("s") || string.equalsIgnoreCase("suppress")) {
          return true;
        }
      }
    }

    return false;
  }

  /**
   * Select explicit hexadecimal output, otherwise ordinary decimal integer output.
   *
   * @return typed presentation; decimal is the default
   */
  public NumericRepresentation numericRepresentation() {
    if (args != null) {
      for (String argument : args) {
        if (argument.equalsIgnoreCase("hex") || argument.equalsIgnoreCase("hexadecimal"))
          return NumericRepresentation.HEXADECIMAL;
      }
    }
    return NumericRepresentation.DECIMAL;
  }
}
