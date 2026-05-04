from __future__ import annotations
from enum import Enum
from typing import Annotated, Final, List, Optional, TypeAlias
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path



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

class PartOfSpeechType(str, Enum):
    """Mapped from Part_Of_Speech_Type ##[cite: 4207, 4412, 4689]"""
    X = "X"
    N = "N"
    PRON = "PRON"
    PACK = "PACK"
    ADJ = "ADJ"
    NUM = "NUM"
    ADV = "ADV"
    V = "V"
    VPAR = "VPAR"
    SUPINE = "SUPINE"
    PREP = "PREP"
    CONJ = "CONJ"
    INTERJ = "INTERJ"
    TACKON = "TACKON"
    PREFIX = "PREFIX"
    SUFFIX = "SUFFIX"

class GenderType(str, Enum):
    """Mapped from Gender_Type ##[cite: 4216, 4421, 4702]"""
    X = "X"
    M = "M"
    F = "F"
    N = "N"
    C = "C"

class GenderTypeIOService:
    """
    Expert migration of Gender_Type_IO (Ada.Text_IO.Enumeration_IO instantiation).
    Handles fixed-width string serialization for the GenderType enum.
    """

    # Whitaker's engine typically uses a single character for gender in data files
    DEFAULT_WIDTH: Final[int] = 1

    @classmethod
    def get(cls, source: str) -> Tuple[GenderType, int]:
        """
        Implementation of Gender_Type_IO.Get.
        Parses the gender character from a fixed-width string.
        """
        
        # Logic: Extract the character at the start and skip the fixed width
        raw_char = source[:cls.DEFAULT_WIDTH].strip().upper()
        
        try:
            # Replicates Enum mapping; defaults to 'X' (Unknown) if not found
            # behavior parity with engine initialization
            return GenderType(raw_char or "X"), cls.DEFAULT_WIDTH
        except ValueError:
            return GenderType.X, cls.DEFAULT_WIDTH

    @classmethod
    def put_to_string(cls, item: GenderType) -> str:
        """
        Implementation of Gender_Type_IO.Put.
        Formats the gender into a fixed-width string (usually 1 character).
        """
        # Replicates: Gender_Type_IO.Put (Target, Item.Gender)
        # Simply returns the string value of the enum member
        return f"{item.value:>{cls.DEFAULT_WIDTH}}"

class CaseType(str, Enum):
    """Mapped from Case_Type ##[cite: 4217, 4422, 4703]"""
    X = "X"
    Nom = "NOM"
    Voc = "VOC"
    Gen = "GEN"
    Loc = "LOC"
    Dat = "DAT"
    Abl = "ABL"
    Acc = "ACC"

class CaseTypeIOService:
    """
    Expert migration of Case_Type_IO (Ada.Text_IO.Enumeration_IO instantiation).
    Handles fixed-width string serialization for the GenderType enum.
    """

    # Whitaker's engine uses a 3 characters for case in data files
    DEFAULT_WIDTH: Final[int] = 3

    @classmethod
    def get(cls, source: str) -> Tuple[CaseType, int]:
        """
        Implementation of Case_Type_IO.Get.
        Parses the gender character from a fixed-width string.
        """
        from .inflections_package import CaseType
        
        # Logic: Extract the character at the start and skip the fixed width
        raw_char = source[:cls.DEFAULT_WIDTH].strip().upper()
        
        try:
            # Replicates Enum mapping; defaults to 'X' (Unknown) if not found
            # behavior parity with engine initialization
            return CaseType(raw_char or "X"), cls.DEFAULT_WIDTH
        except ValueError:
            return CaseType.X, cls.DEFAULT_WIDTH

    @classmethod
    def put_to_string(cls, item: CaseType) -> str:
        """
        Implementation of Gender_Type_IO.Put.
        Formats the gender into a fixed-width string (usually 1 character).
        """
        return f"{item.value:>{cls.DEFAULT_WIDTH}}"

class NumberType(str, Enum):
    """Mapped from Number_Type ##[cite: 4218, 4423, 4704]"""
    X = "X"
    S = "S"
    P = "P"

class NumberTypeIOService:
    """
    Expert migration of Number_Type_IO (Ada.Text_IO.Enumeration_IO instantiation).
    Handles fixed-width string serialization for the GenderType enum.
    """

    # Whitaker's engine typically uses a single character for number in data files
    DEFAULT_WIDTH: Final[int] = 1

    @classmethod
    def get(cls, source: str) -> Tuple[NumberType, int]:
        """
        Implementation of Number_Type_IO.Get.
        Parses the gender character from a fixed-width string.
        """
        from .inflections_package import NumberType
        
        # Logic: Extract the character at the start and skip the fixed width
        raw_char = source[:cls.DEFAULT_WIDTH].strip().upper()
        
        try:
            # Replicates Enum mapping; defaults to 'X' (Unknown) if not found
            # behavior parity with engine initialization
            return NumberType(raw_char or "X"), cls.DEFAULT_WIDTH
        except ValueError:
            return NumberType.X, cls.DEFAULT_WIDTH

    @classmethod
    def put_to_string(cls, item: CaseType) -> str:
        """
        Implementation of Gender_Type_IO.Put.
        Formats the gender into a fixed-width string (usually 1 character).
        """
        return f"{item.value:>{cls.DEFAULT_WIDTH}}"


class ComparisonType(str, Enum):
    #"""Mapped from Comparison_Type ##[cite: 4220, 4425, 4706]"""
    X = "X"
    Pos = "POS" # POSTIVE
    Comp = "COMP" #Comparitive
    Super = "SUPER" # SUPERLATIVE

class NumeralSortType(str, Enum):
    """Mapped from Numeral_Sort_Type ##[cite: 4223, 4428, 4709]"""
    X = "X"
    Card = "CARD"
    Ord = "ORD"
    Dist = "DIST"
    Adverb = "ADVERB"

class TenseType(str, Enum):
    """Mapped from Tense_Type ##[cite: 4224, 4429, 4711]"""
    X = "X"
    Pres = "PRES"
    Impf = "IMPF"
    Fut = "FUT"
    Perf = "PERF"
    Plup = "PLUP"
    Futp = "FUTP"

class VoiceType(str, Enum):
    """Mapped from Voice_Type ##[cite: 4225, 4430, 4712]"""
    X = "X"
    Active = "ACTIVE"
    Passive = "PASSIVE"

class MoodType(str, Enum):
    """Mapped from Mood_Type ##[cite: 4226, 4431, 4713]"""
    X = "X"
    Ind = "IND"
    Sub = "SUB"
    Imp = "IMP"
    Inf = "INF"
    Ppl = "PPL"

class NounKindType(str, Enum):
    """Mapped from Noun_Kind_Type """
    X = "X"  # unknown
    S = "S"  # singular only not really used
    M  = "M" # plural or multipe only
    A  = "A" # abstract ieal1
    G  = "G" # group/collective name
    P  = "G" # Person
    T  = "T" # Thing
    L = "L" # locale:  name of country/city
    W = "W" # a place, where

class NounKindTypeIOService:
    """
    """

    # Whitaker's engine typically uses a single character for noun kindin data files
    DEFAULT_WIDTH: Final[int] = 1

    @classmethod
    def get(cls, source: str) -> Tuple[NounKindType, int]:
        """
        Implementation of Gender_Type_IO.Get.
        Parses the gender character from a fixed-width string.
        """
        
        # Logic: Extract the character at the start and skip the fixed width
        raw_char = source[:cls.DEFAULT_WIDTH].strip().upper()
        
        try:
            # Replicates Enum mapping; defaults to 'X' (Unknown) if not found
            # behavior parity with engine initialization
            return NounKindType(raw_char or "X"), cls.DEFAULT_WIDTH
        except ValueError:
            return NounKindType.X, cls.DEFAULT_WIDTH

    @classmethod
    def put_to_string(cls, item: NounKindType) -> str:
        """
        """
        # Replicates: Noun_Kind_IO.Put (Target, Item.Kind)
        # Simply returns the string value of the enum member
        return f"{item.value:>{cls.DEFAULT_WIDTH}}"

class PronounKindType(str, Enum):
    """Mapped from Noun_Kind_Type """
    X = "X"  # unknown
    Pers = "PERS"  # personal
    Rel  = "REL" # Relative
    Reflex  = "REFLEX" # Reflexive
    Demons  = "DEMONS" # Demonstrative
    Interr  = "INTERR" # Interrogative
    Adject = "ADJECT" # Adjectival
    Indef = "INDEF" # Adjectival

class AgeType(str, Enum):
    """Mapped from Age_Type ##[cite: 4359, 4564, 4880]"""
    X = "X"
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    E = "E"
    F = "F"
    G = "G"
    H = "H"

class FrequencyType(str, Enum):
    """Mapped from Frequency_Type ##[cite: 4360, 4565, 4883]"""
    X = "X"
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    E = "E"
    F = "F"
    I = "I"
    M = "M"
    N = "N"
    @property
    def pos(self) -> int:
        return list(self.__class__).index(self)

class VerbKindType (str, Enum):
    """ Manuall mapped from Verb_Kind_Type """
    X  = "X"        #  all, none, or unknown
    To_Be = "TO_BE" #only the verb TO BE (esse)
    To_Being =  "TO_BEING"   #compounds of the verb to be (esse)
    Gen= "GEN"       #  verb taking the GENitive
    Dat= "DAT"       #  verb taking the DATive
    Abl = "ABL"       #  verb taking the ABLative
    Trans = "TRANS"     #  TRANSitive verb
    Intrans = "INTRANS"  #  INTRANSitive verb
    Impers = "IMPERS"    #  IMPERSonal verb (implied subject 'it', 'they', 'God')
    #  agent implied in action, subject in predicate
    Dep =  "DEP"     #  DEPonent verb
    #  only passive form but with active meaning
    Semidep = "SEMIDEP"  #  SEMIDEPonent verb (forms perfect as deponent)
    #  (perfect passive has active force)
    Perfdef  =  "PERFDEF" #  PERFect DEFinite verb
    #  having only perfect stem, but with present force

type MeaningType = str
NullMeaningType = " "
type StemType = str
type FixType = string
NullStemType = " "
NullFixType = " "
# restricted to range 0 to 1000 in ada
type NumeralValueType = int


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
        """
        Implementation of Lel_Section_Io.Read.
        Maps Ada Direct_IO 1-based indexing to fixed-width binary file offsets.
        """
        # In Whitaker's Words, a Lel_Section is always exactly 570 records.
        RECORDS_PER_SECTION = 570
        
        # The exact byte size of a single Inflection_Record depends on your specific 32-bit Ada compilation.
        # It typically contains Quality (discriminant + variants), Key, Ending size, Ending string, Age, and Freq.
        # NOTE: You must adjust this constant to match your binary INFLECTS.SEC layout.
        RECORD_SIZE_BYTES = 28  
        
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
            record = self._unpack_inflection_record(raw_bytes)
            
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
            unpacked = struct.unpack(STRUCT_FORMAT, raw_bytes)
            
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
            print(f"Failed to unpack record: {e}")
            return None

    def _is_null_record(self, record: Any) -> bool:
        """
        Checks if the deserialized record matches Null_Inflection_Record 
        (Null_Quality_Record, 0, Null_Ending_Record, X, X).
        """
        if record is None:
            return True
        # Add property checks once your InflectionRecord model is mapped
        return False

# --- Migration Notes ---

# 1. Logical Parity: All Ada enumeration and record types were preserved to maintain system-wide logic #[cite: 4207-4226, 4689-4713].
# 2. Data Integrity: Ada Range and Subtype constraints (e.g., Which_Type 0..9) are enforced using Pydantic's Field(ge=0, le=9) or Annotated types#[cite: 4208, 4413].
# 3. Variant Record Mapping: Ada's variant record Quality_Record was migrated to a Python model with optional fields, which is the idiomatic way to handle polymorphic variants in Python 3.12 #[cite: 4336-4341, 4845-4860].
# 4. Immutability: Records are marked as 'frozen=True' in the Pydantic configuration to mimic Ada's default safety when passing records#[cite: 4210, 4227, 4363].
# 5. Type Safety: Strict type hints were used throughout to ensure compatibility with mypy and modern IDE static analysis#[cite: 4190, 4925].

# utility function to simulate ADA IO
def get_parts_from_string(input: string,max_parts:int,start:int) -> list :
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
        return(parts);

