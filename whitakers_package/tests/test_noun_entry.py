import pytest
from whitakers_package.inflections_package import DecnRecord,CaseType,GenderType,NumberType
from whitakers_package.dictionary_package import NounEntryIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_noun_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = NounEntryIOService.put_to_string(sample_noun_entry)
    print("STRING is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = NounEntryIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_noun_entry)
    assert deserialized_entry == sample_noun_entry


def test_bytes_conversion(sample_noun_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = NounEntryIOService.to_bytes(sample_noun_entry)
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry, _ = NounEntryIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_noun_entry)
    assert (deserialized_entry == sample_noun_entry)
