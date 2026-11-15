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
from whitakers_package.inflections_package import DecnRecord,CaseType,GenderType,NumberType,QualityRecord,QualityRecordIOService,PartOfSpeechType
from whitakers_package.inflections_package.latin_utils_inflections_package_noun_record_io import NounRecord
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_quality_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    print("Sample QR is", sample_quality_record)
    # 1. Serialize
    serialized_str = QualityRecordIOService.put_to_string(sample_quality_record)
    assert isinstance(serialized_str, str)
    print("String is ",serialized_str)
    
    # 2. Deserialize
    deserialized_entry, _ = QualityRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_quality_record)
    assert deserialized_entry == sample_quality_record


def test_bytes_conversion(sample_quality_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = QualityRecordIOService.to_bytes(sample_quality_record)
    print("GOT QR len of " ,len(serialized_bytes));
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry ,_ = QualityRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_quality_record)
    assert (deserialized_entry == sample_quality_record)


def test_quality_record_pofs_initialization():
    qr = QualityRecord(Pofs=PartOfSpeechType.V)
    assert qr.pofs == PartOfSpeechType.V

