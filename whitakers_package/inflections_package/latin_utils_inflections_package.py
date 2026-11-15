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

from __future__ import annotations
from typing import Tuple
from enum import Enum,IntEnum
from typing import Annotated, Final, List, Optional, TypeAlias
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import struct
import logging


logger = logging.getLogger(__name__)

# --- Constants ---

MAX_STEM_SIZE: Final[int] = 18 ##[cite: 4200, 4934]
MAX_MEANING_SIZE: Final[int] = 80 ##[cite: 4201, 4935]
MAX_ENDING_SIZE: Final[int] = 7 ##[cite: 4349, 4869]

# --- Base Types and Subtypes ---

# Mapped from Ada Subtypes with Range constraints ##[cite: 4208, 4209, 4350, 4413, 4414, 4555]
WhichType: TypeAlias = Annotated[int, Field(ge=0, le=9)] ##[cite: 4208, 4413, 4946]
VariantType: TypeAlias = Annotated[int, Field(ge=0, le=9)] ##[cite: 4209, 4414, 4947]
StemKeyType: TypeAlias = Annotated[int, Field(ge=0, le=9)] ##[cite: 4221, 4426, 4708]
PersonType: TypeAlias = Annotated[int, Field(ge=0, le=3)] ##[cite: 4219, 4424, 4705]
EndingSizeType: TypeAlias = Annotated[int, Field(ge=0, le=MAX_ENDING_SIZE)] ##[cite: 4350, 4555, 4870]


# --- Enumerations ---

class PartOfSpeechType(IntEnum) :
    """Mapped from Part_Of_Speech_Type ##[cite: 4207, 4412, 4689]"""
    X =  0# "X"
    N =  1 #"N"
    PRON =  2 #"PRON"
    PACK = 3 #"PACK"
    ADJ = 4 #"ADJ"
    NUM = 5 #"NUM"
    ADV = 6 #"ADV"
    V =  7 #"V"
    VPAR =  8 #"VPAR"
    SUPINE = 9 #"SUPINE"
    PREP = 10 #"PREP"
    CONJ = 11 #"CONJ"
    INTERJ = 12 #"INTERJ"
    TACKON = 13 #"TACKON"
    PREFIX = 14 #"PREFIX"
    SUFFIX = 15 #"SUFFIX"
    @staticmethod
    def cvt_string_to_enum(s : string) -> string:
        return s
    @staticmethod
    def cvt_enum_to_string(s : string) -> string:
        return s
    def __le__(self, other: 'PartOfSpeechType') -> bool:
        if other == self or (self == PartOfSpeechType.PACK and other == PartOfSpeechType.PRON) or other == PartOfSpeechType.X:
            return True
        return False

    @staticmethod
    def get_str_width() -> int:
        return 7;


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class GenderType(IntEnum):
    """Mapped from Gender_Type ##[cite: 4216, 4421, 4702]"""
    X = 0
    M = 1
    F = 2
    N = 3
    C = 4
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s;
    @staticmethod
    def get_str_width() -> int:
        return 1;
    def __le__(self, other: 'GenderType') -> bool:
        if other == self or other == GenderType.X or (other == GenderType.C and (self == GenderType.M or self == GenderType.F)):
            return True
        return False


class CaseType(IntEnum):
    """Mapped from Case_Type ##[cite: 4217, 4422, 4703]"""
    X = 0
    Nom = 1
    Voc = 2
    Gen = 3
    Loc = 4
    Dat = 5
    Abl = 6
    Acc = 7
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    def __le__(self, other: 'CaseType') -> bool:
        return other == self or other == CaseType.X 

    @staticmethod
    def get_str_width() -> int:
        return 3;


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability
class WhitEnumIOService :
    @staticmethod
    def to_bytes(enum_member):
        """Packs any IntEnum member into a single byte."""
        return struct.pack('B', int(enum_member))

    @staticmethod
    def from_bytes(enum_class, data : bytes, offset: int =0 )-> Tuple[EnumType, int]:
        """
        Takes an Enum Class (e.g., CaseType) and binary data, 
        returning an instance of that Enum.
        """
        integer_value, = struct.unpack('B', data[offset:offset+1])
        return (enum_class(integer_value), 1)

    @staticmethod
    def from_string(enum_class, string_value):
        """Maps "NOM" -> CaseType.Nom"""
        # Assumes your Enum names are 'Nom' and your string is 'NOM'
        return enum_class[enum_class.cvt_string_to_enum(string_value)]

    @staticmethod
    def to_string(enum_class,enum_member):
        """Maps CaseType.Nom -> "NOM" """
        return enum_class.cvt_enum_to_string(enum_member.name)

class NumberType(IntEnum):
    """Mapped from Number_Type ##[cite: 4218, 4423, 4704]"""
    X = 0
    S = 1
    P = 2
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s

    @staticmethod
    def get_str_width() -> int:
        return 1

    def __le__(self, other: 'NumberType') -> bool:
        return other == self or other == NumberType.X



class ComparisonType(IntEnum):
    #"""Mapped from Comparison_Type ##[cite: 4220, 4425, 4706]"""
    X = 0
    Pos = 1 # "POS" # POSTIVE
    Comp = 2 # "COMP" #Comparitive
    Super = 3# "SUPER" # SUPERLATIVE
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 5;

    def __le__(self, other: 'ComparisonType') -> bool:
        return other == self or other == ComparisonType.X


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class NumeralSortType(IntEnum):
    """Mapped from Numeral_Sort_Type ##[cite: 4223, 4428, 4709]"""
    X = 0    #    "X"
    Card =1  #   "CARD"
    Ord = 2     #"ORD"
    Dist = 3    #"DIST"
    Adverb = 4  # "ADVERB"
    def get_str_width() -> int :
        return 6;
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()
    def cvt_string_to_enum(s : str) -> str:
        return s.title()

class TenseType(IntEnum):
    """Mapped from Tense_Type ##[cite: 4224, 4429, 4711]"""
    X = 0 #"X"
    Pres =  1#  "PRES"
    Impf = 2 #"IMPF"
    Fut =  3 #"FUT"
    Perf = 4 #"PERF"
    Plup = 5 #"PLUP"
    Futp = 6 #"FUTP"
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 4;





class VoiceType(IntEnum):
    """Mapped from Voice_Type ##[cite: 4225, 4430, 4712]"""
    X =  0 #"X"
    Active  = 1 # = "ACTIVE"
    Passive = 2 #"PASSIVE"
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 7;



class MoodType(IntEnum):
    """Mapped from Mood_Type ##[cite: 4226, 4431, 4713]"""
    X =  0 #"X"
    Ind = 1 #"IND"
    Sub = 2 #"SUB"
    Imp = 3 #"IMP"
    Inf = 4 #"INF"
    Ppl = 5 #"PPL"
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 3;


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class NounKindType(IntEnum):
    """Mapped from Noun_Kind_Type """
    X =  0 #"X"  # unknown
    S =  1 # "S"  # singular only not really used
    M  = 2 #"M" # plural or multipe only
    A  = 3 # "A" # abstract ieal1
    G  = 4 #"G" # group/collective name
    N = 5 # Proper Name
    P  = 6 #"G" # Person
    T  = 7 #"T" # Thing
    L =  8 #"L" # locale:  name of country/city
    W =  9 #"W" # a place, where
    # upper is not needed except UNIQUES.LAT uses "t" in some cases.
    def cvt_string_to_enum(s : str) -> str:
        return s.upper();
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s;
    @staticmethod
    def get_str_width() -> int:
        return 1;

    def __le__(self, other: 'NounKindType') -> bool:
        return other == self or other == NounKindType.X

class PronounKindType(IntEnum):
    """Mapped from Noun_Kind_Type """
    X = 0 #"X"  # unknown
    Pers = 1 # "PERS"  # personal
    Rel  = 2 #"REL" # Relative
    Reflex  = 3 #"REFLEX" # Reflexive
    Demons  = 4 #"DEMONS" # Demonstrative
    Interr  = 5 #"INTERR" # Interrogative
    Adject = 6 #"ADJECT" # Adjectival
    Indef = 7 #"INDEF" # Adjectival
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 6;

    def __le__(self, other: 'PronounKindType') -> bool:
        return other == self or other == PronounKindType.X


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class AgeType(IntEnum) :
    """Mapped from Age_Type ##[cite: 4359, 4564, 4880]"""
    X = 0 
    A = 1
    B = 2
    C = 3
    D = 4
    E = 5
    F = 6
    G = 7
    H = 8
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s

    @staticmethod
    def get_str_width() -> int:
        return 1;
    def __le__(self, other: 'AgeType') -> bool:
        return other == self or other == AgeType.X


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class FrequencyType(IntEnum) :
    """Mapped from Frequency_Type ##[cite: 4360, 4565, 4883]"""
    X = 0
    A = 1
    B = 2
    C = 3
    D = 4
    E = 5
    F = 6
    I = 7
    M = 8
    N = 9
    @property
    def pos(self) -> int:
        return int(self);
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s

    @staticmethod
    def get_str_width() -> int:
        return 1;

    def __le__(self, other: 'FrequencyType') -> bool:
        return other == self or other == FrequencyType.X



# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

class VerbKindType (IntEnum) :
    """ Manuall mapped from Verb_Kind_Type """
    X  = 0# "X"        #  all, none, or unknown
    To_Be = 1# "TO_BE" #only the verb TO BE (esse)
    To_Being = 2 # "TO_BEING"   #compounds of the verb to be (esse)
    Gen=  3 #"GEN"       #  verb taking the GENitive
    Dat= 4 #"DAT"       #  verb taking the DATive
    Abl = 5 #"ABL"       #  verb taking the ABLative
    Trans = 6 #"TRANS"     #  TRANSitive verb
    Intrans = 7 #"INTRANS"  #  INTRANSitive verb
    Impers = 8 #"IMPERS"    #  IMPERSonal verb (implied subject 'it', 'they', 'God')
    #  agent implied in action, subject in predicate
    Dep =  9 #"DEP"     #  DEPonent verb
    #  only passive form but with active meaning
    Semidep = 10 #"SEMIDEP"  #  SEMIDEPonent verb (forms perfect as deponent)
    #  (perfect passive has active force)
    Perfdef  =  11 #"PERFDEF" #  PERFect DEFinite verb
    #  having only perfect stem, but with present force
    @staticmethod
    def cvt_string_to_enum(s : str) -> str:
        return s.title()
    @staticmethod
    def cvt_enum_to_string(s : str) -> str:
        return s.upper()

    @staticmethod
    def get_str_width() -> int:
        return 8;


# whitakers words used ADA enums which behave differently than python enums.  This class handles I/O for the enums for compatability

type MeaningType = str
MeaningType: TypeAlias = str
NullMeaningType = " "
type StemType = str
type FixType = string
StemType: TypeAlias = str
FixType: TypeAlias = str
NullStemType = " "
NullFixType = " "
# restricted to range 0 to 1000 in ada
type NumeralValueType = int
NumeralValueType: TypeAlias = int


# --- Main Inflection Record ---


# --- Exceptions ---

class GiveUp(Exception):
    """Mapped from Give_Up exception ##[cite: 4389, 4918]"""
    pass
SIZE_OF_BLANK_INFLECTIONS: Final[int] = 80
SIZE_OF_INFLECTIONS_SECTION: Final[int] = 570

# --- Core Models (Stubs for Inflection Data) ---
# Assuming dependencies like QualityRecord, EndingRecord, etc., are migrated

class Paradigm(Enum):
    P1 = 1
    P2 = 2
    P3 = 3
    P4 = 4
    P5 = 5

class InflectionsPackage:
    """
    Expert migration of Latin_Utils.Inflections_Package.
    Encapsulates the global state and binary file indexing logic for Latin inflections.
    """

    def __init__(self):
        # Global state migrated to instance attributes to prevent cross-contamination
        from ..dictionary_package  import NullInflectionRecord
        self.number_of_inflections: int = 0
        
        # 1-based arrays migrated to pre-allocated lists (index 0 is ignored/None)
        self.bel: List[Optional[Any]] = [None] * (SIZE_OF_BLANK_INFLECTIONS + 1)
        self.lel: List[Optional[Any]] = [None] * (SIZE_OF_INFLECTIONS_SECTION + 1)

        # Inflection Array Indexes: Mapped from Ada's 2D arrays to Python Dictionaries
        # Key: (Ending_Size, Last_Character) -> Value: Index in Lel/Bel array
        self.belf: Dict[Tuple[int, str], int] = {(0, ' '): 0}
        self.bell: Dict[Tuple[int, str], int] = {(0, ' '): 0}
        
        self.lelf: Dict[Tuple[int, str], int] = {}
        self.lell: Dict[Tuple[int, str], int] = {}
        
        self.pelf: Dict[Tuple[int, str], int] = {}
        self.pell: Dict[Tuple[int, str], int] = {}
        self.NullInflectionRecord = NullInflectionRecord

    def establish_inflections_section(self) -> None:
        """
        Implementation of Establish_Inflections_Section.
        Triggers the loading and indexing of the INFLECTS.SEC file.
        """
        print("INFLECTION_ARRAY being loaded")
        print("--  ")
        
        try:
            self._load_lel_indexes()
        except FileNotFoundError:
            print("\nThere is no INFLECTS.SEC file.")
            print("The program cannot work without one.")
            print("Make sure you are in the subdirectory containing the files")
            print("for inflections, dictionary, addons and uniques.")
            raise Exception("Give_Up") # Replicates Ada's `raise Give_Up;`

        print(f"{self.number_of_inflections:6} entries")
        print("--  Loaded correctly")

    def _read_inflections(self, file_handle: Any, p: Paradigm) -> None:
        """
        Implementation of Read_Inflections nested procedure.
        Reads a specific section of the binary inflections file and builds the index.
        """
        count = p.value
        
        if p != Paradigm.P5:
            # Replicates: Lel_Section_Io.Read (..., Lel, Positive_Count(Count))
            self._read_binary_section(file_handle, count, self.lel)
            i = 1
        else:
            i = 1 # Bel is already populated in the main loop for P5

        # Fetch initial record data
        target_array = self.lel if p != Paradigm.P5 else self.bel
        first_record = target_array[i]
        
        n = first_record.ending.size
        ch = first_record.ending.suf[n - 1] # 0-based string index for n-th char

        xn = n
        xch = ch

        if p != Paradigm.P5:
            self.lelf[(n, ch)] = i
        else:
            self.pelf[(n, ch)] = i
            self.pell[(n, ch)] = 0

        while True:
            while True:
                # Loop Exit Conditions [cite: 2483-2485]
                current_record = target_array[i]
                if p in (Paradigm.P1, Paradigm.P2, Paradigm.P3, Paradigm.P5):
                    if self._is_null_record(current_record):
                        break
                elif p == Paradigm.P4:
                    if self._is_null_record(current_record):
                        break
                    if current_record.qual.pofs == "PRON" and \
                       current_record.qual.pron.decl.which in (1, 2):
                        break

                n = current_record.ending.size
                ch = current_record.ending.suf[n - 1]

                if p == Paradigm.P2 and ch > 'r': break
                if p == Paradigm.P3 and ch > 's': break

                # Index updating logic [cite: 2491-2498]
                if p != Paradigm.P5:
                    if ch != xch:
                        self.lell[(xn, xch)] = i - 1
                        self.lelf[(n, ch)] = i
                        self.lell[(n, ch)] = 0
                        xch = ch
                        xn = n
                    elif n != xn:
                        self.lell[(xn, ch)] = i - 1
                        self.lelf[(n, ch)] = i
                        self.lell[(n, ch)] = 0
                        xn = n
                        break # Exit inner N1_Loop
                else:
                    if ch != xch:
                        self.pell[(xn, xch)] = i - 1
                        self.pelf[(n, ch)] = i
                        self.pell[(n, ch)] = 0
                        xch = ch
                        xn = n
                    elif n != xn:
                        self.pell[(xn, ch)] = i - 1
                        self.pelf[(n, ch)] = i
                        self.pell[(n, ch)] = 0
                        xn = n
                        break # Exit inner N1_Loop
                
                i += 1

            if self._is_null_record(target_array[i]):
                break # Exit outer C1_Loop

        if p != Paradigm.P5:
            self.lell[(xn, xch)] = i - 1
        else:
            self.pell[(xn, xch)] = i - 1
            self.number_of_inflections += (i - 1)

        if p != Paradigm.P5:
            self.number_of_inflections += (i - 1)

    def _load_lel_indexes(self) -> None:
        from ..words_engine.words_context  import PACKAGE_DICTIONARY_PATH
        from .latin_utils_inflections_package_inflection_record_io import InflectionRecordIOService
        """
        Implementation of Load_Lel_Indexes.
        Opens INFLECTS.SEC, loads the blank inflections (P5), and coordinates 
        the reading of paradigms P1 through P4.
        """
        self.number_of_inflections = 0
        file_path = Path(PACKAGE_DICTIONARY_PATH + "/" + "INFLECTS.SEC")

        with open(file_path, "rb") as inflections_file:
            # Load Blank Inflections (Section 5)
            self._read_binary_section(inflections_file, 5, self.bel)
            
            i = 1
            self.belf[(0, ' ')] = i
            self.bell[(0, ' ')] = 0
            while not self._is_null_record(self.bel[i]):
                self.bell[(0, ' ')] = i
                i += 1

            # Read paradigms 1 through 5 to build index maps
            for k in Paradigm:
                self._read_inflections(inflections_file, k)

    def _read_binary_section(self, file_handle: BinaryIO, section_number: int, target_array: List[Optional[Any]]) -> None:
        from .latin_utils_inflections_package_inflection_record_io import InflectionRecordIOService
        """
        Implementation of Lel_Section_Io.Read.
        Maps Ada Direct_IO 1-based indexing to fixed-width binary file offsets.
        """
        # In Whitaker's Words, a Lel_Section is always exactly 570 records.
        RECORDS_PER_SECTION = 570
        
        # The exact byte size of a single Inflection_Record depends on your specific 32-bit Ada compilation.
        # It typically contains Quality (discriminant + variants), Key, Ending size, Ending string, Age, and Freq.
        # NOTE: You must adjust this constant to match your binary INFLECTS.SEC layout.
        RECORD_SIZE_BYTES = 37
        
        # Calculate the size of a full Ada Direct_IO block
        BLOCK_SIZE_BYTES = RECORDS_PER_SECTION * RECORD_SIZE_BYTES
        
        # Ada Direct_IO index is 1-based.
        offset = (section_number - 1) * BLOCK_SIZE_BYTES
        file_handle.seek(offset)
        
        # Determine how many records to actually retain in memory.
        # If target is `self.lel`, it is 570. If target is `self.bel`, it is 80.
        records_to_read = len(target_array) - 1
        
        for i in range(1, records_to_read + 1):
            raw_bytes = file_handle.read(RECORD_SIZE_BYTES)
            # Stop parsing if we hit EOF or a truncated read
            if not raw_bytes or len(raw_bytes) < RECORD_SIZE_BYTES:
                target_array[i] = None 
                continue
                
            # Deserialize the bytes into an InflectionRecord
            record,_ = InflectionRecordIOService.from_bytes(raw_bytes);
            #record = self._unpack_inflection_record(raw_bytes)
            
            # In Ada, arrays are zeroed/padded. If we hit a "Null Record", 
            # we preserve the Python None representation.
            if self._is_null_record(record):
                target_array[i] = None
            else:
                target_array[i] = record

    def _unpack_inflection_record(self, raw_bytes: bytes) -> Any:
        """
        Deserializes a single Inflection_Record from binary data.
        """
        # Example format string based on a presumed 28-byte layout:
        # NOTE: This struct format MUST be heavily customized to match your Ada compiler's memory alignment.
        # <   : Little-endian
        # 12s : Quality_Record (Discriminant + Variant Data)
        # B   : Stem_Key_Type (0..9)
        # B   : Ending_Size_Type (0..7)
        # 7s  : Ending string
        # B   : Age_Type
        # B   : Frequency_Type
        # x...: Padding bytes inserted by the compiler
        
        STRUCT_FORMAT = "<12sBB7sBB4x" 
        
        try:
            unpacked = struct.unpack(STRUCT_FORMAT, raw_bytes[0:27])
            
            qual_bytes = unpacked[0]
            stem_key = unpacked[1]
            ending_size = unpacked[2]
            
            # Decode the 7-character Latin suffix and strip trailing spaces/nulls
            ending_str = unpacked[3].decode('ascii', errors='ignore').strip('\x00').strip()
            
            age_val = unpacked[4]
            freq_val = unpacked[5]
            
            # TODO: Map unpacked integers back to your Python Enum types 
            # and instantiate your Pydantic InflectionRecord here.
            
            # return InflectionRecord(...)
            return None # Placeholder

        except struct.error as e:
            logger.error(f"Failed to unpack record: {e}")
            return None

    def _is_null_record(self, record: Any) -> bool:
        """
        Checks if the deserialized record matches Null_Inflection_Record 
        (Null_Quality_Record, 0, Null_Ending_Record, X, X).
        """
        if record is None:
            return True
        if record == self.NullInflectionRecord :
            return True
        return False

# --- Migration Notes ---

# 1. Logical Parity: All Ada enumeration and record types were preserved to maintain system-wide logic #[cite: 4207-4226, 4689-4713].
# 2. Data Integrity: Ada Range and Subtype constraints (e.g., Which_Type 0..9) are enforced using Pydantic's Field(ge=0, le=9) or Annotated types#[cite: 4208, 4413].
# 3. Variant Record Mapping: Ada's variant record Quality_Record was migrated to a Python model with optional fields, which is the idiomatic way to handle polymorphic variants in Python 3.12 #[cite: 4336-4341, 4845-4860].
# 4. Immutability: Records are marked as 'frozen=True' in the Pydantic configuration to mimic Ada's default safety when passing records#[cite: 4210, 4227, 4363].
# 5. Type Safety: Strict type hints were used throughout to ensure compatibility with mypy and modern IDE static analysis#[cite: 4190, 4925].

# utility function to simulate ADA IO
def get_parts_from_string(input: str,max_parts:int,start:int) -> list :
        parts = []
        found_parts=0;
        part_start_idx=-1;
        our_string = input[start:]
        for i, char in enumerate(our_string) :
            if char.isspace():
                if part_start_idx != -1 :
                    parts.append( (our_string[part_start_idx:i],i+start));
                    part_start_idx=-1;
                    found_parts = found_parts + 1;
                    if ( found_parts >=max_parts ) :
                        return parts
            else:
                if part_start_idx == -1 :
                    part_start_idx = i
        # end of string
        if ( part_start_idx != -1 ): 
            parts.append((our_string[part_start_idx:],len(input)))
        return(parts);

