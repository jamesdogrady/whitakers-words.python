import pytest
from whitakers_package.support_utils.support_utils_word_support_package import DictionaryStem,DictionaryStemIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_dict_stem):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = DictionaryStemIOService.to_string(sample_dict_stem)
    print("DICTIONARY STEM STRING is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry = DictionaryStemIOService.from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_dict_stem)
    assert deserialized_entry == sample_dict_stem


def test_bytes_conversion(sample_dict_stem):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = DictionaryStemIOService.to_bytes(sample_dict_stem)
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry,_  = DictionaryStemIOService.from_bytes(serialized_bytes)
    assert(deserialized_entry.stem[0:len(sample_dict_stem.stem)] == sample_dict_stem.stem)
    deserialized_entry.stem = sample_dict_stem.stem
    print("TEST ",deserialized_entry, sample_dict_stem)
    assert (deserialized_entry == sample_dict_stem)
