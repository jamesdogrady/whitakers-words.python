#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import pytest
from whitakers_package.inflections_package import InflectionRecordIOService 
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age


# --- TESTS ---
def test_string_conversion(sample_inflection_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = InflectionRecordIOService.put_to_string(sample_inflection_record)
    print("IR String is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = InflectionRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_inflection_record)
    # test the parts .
    assert deserialized_entry.qual == sample_inflection_record.qual
    assert deserialized_entry.key == sample_inflection_record.key
    assert deserialized_entry.age == sample_inflection_record.age
    assert deserialized_entry.freq == sample_inflection_record.freq
    assert deserialized_entry.ending.size == sample_inflection_record.ending.size
    assert deserialized_entry.ending.suf.strip() == sample_inflection_record.ending.suf


def test_bytes_conversion(sample_inflection_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = InflectionRecordIOService.to_bytes(sample_inflection_record)
    print("test_binary conversion:  sample structure is",InflectionRecordIOService.put_to_string(sample_inflection_record));
    print("InflectionRecord Bytes len",len(serialized_bytes),"hex>",serialized_bytes.hex(" "),"<");
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry ,_ = InflectionRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_inflection_record)
    assert deserialized_entry.qual == sample_inflection_record.qual
    assert deserialized_entry.key == sample_inflection_record.key
    assert deserialized_entry.age == sample_inflection_record.age
    assert deserialized_entry.freq == sample_inflection_record.freq
    assert deserialized_entry.ending.size == sample_inflection_record.ending.size
    assert deserialized_entry.ending.suf.strip() == sample_inflection_record.ending.suf
