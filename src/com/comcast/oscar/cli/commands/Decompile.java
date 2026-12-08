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
   * Get Decompile Insert arguments
   *
   * @param args
   */
  public Decompile(String[] args) {
    this.args = args;
    checkVerbose();
    checkDotted();
  }

  /**
   * Set option parameters for command Decompile
   *
   * @return Option
   */
  public static final Option OptionParameters() {
    OptionBuilder.withArgName("v{erbose}> <d{otted}> <s{uppress}> <decimal");
    OptionBuilder.hasArgs();
    OptionBuilder.hasOptionalArgs();
    OptionBuilder.withValueSeparator(' ');
    OptionBuilder.withLongOpt("decompile");
    OptionBuilder.withDescription(
        "Decompile binary to text. Option v for full TLV display. Option d for dotted notation."
            + " Option s suppresses comments. Option decimal selects numeric decimal output.");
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
   * Select decimal output only on the explicit optional decompile argument.
   *
   * @return typed presentation; legacy invocations remain hexadecimal
   */
  public NumericRepresentation numericRepresentation() {
    if (args != null) {
      for (String argument : args) {
        if (argument.equalsIgnoreCase("decimal")) return NumericRepresentation.DECIMAL;
      }
    }
    return NumericRepresentation.HEXADECIMAL;
  }
}
