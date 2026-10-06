import pytest
from whitakers_package.dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,DictionaryEntryIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_dictionary_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = DictionaryEntryIOService.put_to_string(sample_dictionary_entry)
    print("STRING is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = DictionaryEntryIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_dictionary_entry)
    assert deserialized_entry == sample_dictionary_entry


def test_bytes_conversion(sample_dictionary_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = DictionaryEntryIOService.to_bytes(sample_dictionary_entry)
    assert isinstance(serialized_bytes, bytes)
    # note:  on construction, the stems aren't formatted, cause it's just a string.  Convert to/from string
    # before doing the comparision.
    # 2. Deserialize
    deserialized_entry,_  = DictionaryEntryIOService.from_bytes(serialized_bytes)
    i=0;
    match=True
    while i<len(deserialized_entry.stems) :
        if (not (deserialized_entry.stems[i].strip()  == sample_dictionary_entry.stems[i].strip() )) : 
            match=False;
        i = i + 1
    if ( not (deserialized_entry.part ==  sample_dictionary_entry.part)) :
        match = False;
    if ( not (deserialized_entry.tran ==  sample_dictionary_entry.tran )) :
        match = False;
    if ( not (deserialized_entry.mean ==  sample_dictionary_entry.mean)) :
        match = False;
    print("TEST ",deserialized_entry, sample_dictionary_entry)
    assert match 
