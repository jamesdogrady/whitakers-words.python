from __future__ import annotations
from typing import Final, List, Optional, Tuple, TextIO, TypeAlias, Annotated
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path

# --- Dependencies from Latin_Utils (Import context) ---
from ..inflections_package import (
    StemType, PartOfSpeechType, MeaningType, StemKeyType,
    NullStemType, NullMeaningType, MAX_STEM_SIZE, MAX_MEANING_SIZE
)
from ..dictionary_package import (
        AdjectiveEntry,
        NounEntry,
        PronounEntry,
        PropackEntry,
        NumeralEntry, AdverbEntry, VerbEntry
)
from .support_utils_addons_package_target_entry_io import StringsPackage

# --- Type Aliases and Subtypes ---

FixType: TypeAlias = StemType
NullFixType: Final[StemType] = NullStemType
MaxFixSize: Final[int] = MAX_STEM_SIZE

TargetPofsType: TypeAlias = Annotated[
    PartOfSpeechType, 
    Field(description="Range X .. V") # ##[cite: 3177, 3247]
]

# --- Core Addons Data Models ---

class TargetEntry(BaseModel):
    """
    Expert migration of variant record Target_Entry.
    Represents POS-specific metadata for addon transformations .
    """
    model_config = ConfigDict(frozen=True)
    pofs: TargetPofsType = PartOfSpeechType.X
    
    # Optional variant fields ##[cite: 3178-3185, 3248-3255]
    n: Optional[NounEntry] = None
    pron: Optional[PronounEntry] = None
    pack: Optional[PropackEntry] = None
    adj: Optional[AdjectiveEntry] = None
    num: Optional[NumeralEntry] = None
    adv: Optional[AdverbEntry] = None
    v: Optional[VerbEntry] = None

class TackonEntry(BaseModel):
    """Entry containing a base target entry for enclitics##[cite: 3191, 3261]."""
    model_config = ConfigDict(frozen=True)
    base: TargetEntry = Field(default_factory=lambda: TargetEntry())

class PrefixEntry(BaseModel):
    """Entry defining root and target POS for prefixes ##[cite: 3197-3198, 3267-3268]."""
    model_config = ConfigDict(frozen=True)
    root: PartOfSpeechType = PartOfSpeechType.X
    target: PartOfSpeechType = PartOfSpeechType.X

class SuffixEntry(BaseModel):
    """Entry defining transformations for suffixes ##[cite: 3204-3206, 3274-3276]."""
    model_config = ConfigDict(frozen=True)
    root: PartOfSpeechType = PartOfSpeechType.X
    root_key: StemKeyType = 0
    target: TargetEntry = Field(default_factory=lambda: TargetEntry())
    target_key: StemKeyType = 0

# --- Addon Items ---

class TackonItem(BaseModel):
    """Runtime item for tackon processing ##[cite: 3212-3213, 3282-3283]."""
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.TACKON
    tack: StemType = NullStemType
    entr: TackonEntry = Field(default_factory=TackonEntry)
    mnpc: int = 0

class PrefixItem(BaseModel):
    """Runtime item for prefix processing ##[cite: 3214-3216, 3284-3286]."""
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.PREFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: PrefixEntry = Field(default_factory=PrefixEntry)
    mnpc: int = 0

class SuffixItem(BaseModel):
    """Runtime item for suffix processing ##[cite: 3217-3219, 3287-3289]."""
    model_config = ConfigDict(validate_assignment=True)
    pofs: PartOfSpeechType = PartOfSpeechType.SUFFIX
    fix: FixType = NullFixType
    connect: str = Field(default=" ", min_length=1, max_length=1)
    entr: SuffixEntry = Field(default_factory=SuffixEntry)
    mnpc: int = 0

# --- Addons Package Implementation ---

class AddonsPackage:
    """
    Expert migration of Support_Utils.Addons_Package to Python 3.12+.
    Handles loading and transformation of Latin prefixes, suffixes, and tackons##[cite: 3169, 3232].
    """

    def __init__(self):
        # Global state migrated to instance attributes 
        self.tackons: List[TackonItem] = [TackonItem() for _ in range(20)]
        self.packons: List[TackonItem] = [TackonItem() for _ in range(25)]
        self.tickons: List[PrefixItem] = [PrefixItem() for _ in range(10)]
        self.prefixes: List[PrefixItem] = [PrefixItem() for _ in range(130)]
        self.suffixes: List[SuffixItem] = [SuffixItem() for _ in range(185)]
        self.means: List[MeaningType] = [NullMeaningType for _ in range(370)]
        
        self.num_tickons: int = 0
        self.num_tackons: int = 0
        self.num_packons: int = 0
        self.num_prefixes: int = 0
        self.num_suffixes: int = 0

    @staticmethod
    def equ(s1: str, s2: str) -> bool:
        """
        Logic parity: Latin string equality where 'u' and 'v' are interchangeable .
        """
        if len(s1) != len(s2):
            return False
        for c1, c2 in zip(s1.lower(), s2.lower()):
            if c2 in ('u', 'v'):
                if c1 not in ('u', 'v'): return False
            elif c1 != c2:
                return False
        return True

    @staticmethod
    def extract_fix(source: str) -> Tuple[FixType, str]:
        """
        Expert migration of procedure Extract_Fix .
        Parses a stem followed by an optional connector character.
        """
        st = source.strip()
        if not st:
            return NullFixType, " "
        
        # Find first gap after non-space sequence ##[cite: 3319-3320]
        parts = st.split(None, 1)
        fix_part = StringsPackage.head(parts[0], MaxFixSize)
        
        # Determine connector character ##[cite: 3321-3323]
        connect = " "
        if len(parts) > 1:
            remainder = parts[1].lstrip()
            if remainder:
                connect = remainder[0]
                
        return fix_part, connect

    def subtract_tackon(self, word: str, item: TackonItem) -> str:
        """Removes an enclitic tackon from the end of a word ##[cite: 3227, 3374-3379]."""
        wd = StringsPackage.trim(word)
        tk = StringsPackage.trim(item.tack)
        
        # Logic: Check word length and Latin-equivalent suffix ##[cite: 3377]
        if len(wd) > len(tk) and self.equ(wd[-len(tk):], tk):
            return wd[:-len(tk)]
        return word

    def subtract_prefix(self, word: str, item: PrefixItem) -> StemType:
        """Removes a prefix from the start of a word ##[cite: 3227, 3379-3384]."""
        wd = StringsPackage.trim(word)
        fx = StringsPackage.trim(item.fix)
        z = len(fx)
        
        # Logic: Matches start and checks connect character constraint ##[cite: 3381]
        if len(wd) > z and self.equ(wd[:z], fx):
            if item.connect == " " or (len(wd) > z and wd[z] == item.connect):
                return StringsPackage.head(wd[z:], MAX_STEM_SIZE)
        return StringsPackage.head(wd, MAX_STEM_SIZE)

    def subtract_suffix(self, word: str, item: SuffixItem) -> StemType:
        """Removes a suffix from the end of a word ##[cite: 3229, 3384-3392]."""
        wd = StringsPackage.trim(word)
        fx = StringsPackage.trim(item.fix)
        z = len(fx)
        
        # Logic: Matches end and checks connect character before suffix ##[cite: 3388]
        if len(wd) > z and self.equ(wd[-z:], fx):
            if item.connect == " " or (len(wd) > z and wd[-(z+1)] == item.connect):
                return StringsPackage.head(wd[:-z], MAX_STEM_SIZE)
        return StringsPackage.head(wd, MAX_STEM_SIZE)

    def add_prefix(self, stem: StemType, item: PrefixItem) -> StemType:
        """Concatenates a prefix to a stem ##[cite: 3230, 3392-3394]."""
        combined = StringsPackage.trim(item.fix) + stem
        return StringsPackage.head(combined, MAX_STEM_SIZE)

    def add_suffix(self, stem: StemType, item: SuffixItem) -> StemType:
        """Concatenates a suffix to a stem ##[cite: 3231, 3395-3397]."""
        combined = StringsPackage.trim(stem) + item.fix
        return StringsPackage.head(combined, MAX_STEM_SIZE)

def load_addons(self, file_path: Path) -> None:
        """
        Expert migration of Load_Addons procedure .
        Reads the ADDONS file and populates the Prefix, Suffix, Tackon, and Packon arrays.
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"No ADDONS file: {file_path}") #[cite: 596]
            return
        except IOError as e:
            print(f"Exception in LOAD_ADDONS: {e}") #[cite: 598]
            return

        # Helper to mimic Get_Non_Comment_Line #[cite: 552]
        def get_non_comment_lines():
            for line in lines:
                s = line.strip()
                if s and not s.startswith("--"):
                    yield s

        line_iter = get_non_comment_lines()
        m_index = 1  # 1-based MNPC Index #[cite: 541]

        while True:
            try:
                line1 = next(line_iter)
            except StopIteration:
                break

            try:
                # 1. Parse Part Of Speech and remainder of the first line #[cite: 553]
                parts = line1.split(None, 1)
                pofs_str = parts[0].upper()
                remainder = parts[1] if len(parts) > 1 else ""
                
                try:
                    pofs = PartOfSpeechType[pofs_str]
                except KeyError:
                    print(f"Bad ADDON    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n{line1}") #[cite: 592-593]
                    break

                # --- TACKON BLOCK ---
                if pofs == PartOfSpeechType.TACKON: ##[cite: 554]
                    ts = StringsPackage.head(remainder.strip(), MAX_STEM_SIZE) #[cite: 554]
                    
                    line2 = next(line_iter) #[cite: 555]
                    tn = self._parse_tackon_entry(line2)  # Replicates: Get (S, Tn, L) #[cite: 555]
                    
                    line3 = next(line_iter) #[cite: 555]
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE) #[cite: 556]

                    # Distinguish between Packons and Tackons #[cite: 556-568]
                    is_packon = False
                    if tn.base.pofs == PartOfSpeechType.PACK and tn.base.pack is not None:
                        # Assuming PropackEntry has a decl.which property per the Ada spec #[cite: 556]
                        if tn.base.pack.decl.which in (1, 2) and mean.startswith("PACKON w/"):
                            is_packon = True

                    if is_packon:
                        self.num_packons += 1 #[cite: 557]
                        idx = self.num_packons - 1
                        self.packons[idx] = TackonItem(
                            pofs=pofs, tack=ts, entr=tn, mnpc=m_index
                        ) #[cite: 558-561]
                    else:
                        self.num_tackons += 1 #[cite: 562]
                        idx = self.num_tackons - 1
                        self.tackons[idx] = TackonItem(
                            pofs=pofs, tack=ts, entr=tn, mnpc=m_index
                        ) #[cite: 563-567]
                    
                    self.means[m_index] = mean #[cite: 562, 568]
                    m_index += 1

                # --- PREFIX BLOCK ---
                elif pofs == PartOfSpeechType.PREFIX: #[cite: 569]
                    fix, connect = self.extract_fix(remainder) #[cite: 569]
                    
                    line2 = next(line_iter) #[cite: 570]
                    pm_entr = self._parse_prefix_entry(line2)  # Replicates: Get (S, Pm.Entr, L) #[cite: 570]
                    
                    line3 = next(line_iter) #[cite: 570]
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE) #[cite: 571]

                    # Distinguish between Tickons and standard Prefixes #[cite: 571-582]
                    if pm_entr.root == PartOfSpeechType.PACK: #[cite: 571]
                        self.num_tickons += 1 #[cite: 571]
                        idx = self.num_tickons - 1
                        self.tickons[idx] = PrefixItem(
                            pofs=pofs, fix=fix, connect=connect, entr=pm_entr, mnpc=m_index
                        ) #[cite: 572-576]
                    else:
                        self.num_prefixes += 1 #[cite: 577]
                        idx = self.num_prefixes - 1
                        self.prefixes[idx] = PrefixItem(
                            pofs=pofs, fix=fix, connect=connect, entr=pm_entr, mnpc=m_index
                        ) #[cite: 578-581]
                    
                    self.means[m_index] = mean #[cite: 577, 582]
                    m_index += 1

                # --- SUFFIX BLOCK ---
                elif pofs == PartOfSpeechType.SUFFIX: #[cite: 583]
                    self.num_suffixes += 1 #[cite: 583]
                    idx = self.num_suffixes - 1
                    
                    fix, connect = self.extract_fix(remainder) #[cite: 584]
                    
                    line2 = next(line_iter) #[cite: 585]
                    suf_entr = self._parse_suffix_entry(line2)  # Replicates: Get (S, Suffixes(Suf).Entr, L) #[cite: 586]
                    
                    line3 = next(line_iter) #[cite: 586]
                    mean = StringsPackage.head(line3, MAX_MEANING_SIZE) #[cite: 587]

                    self.suffixes[idx] = SuffixItem(
                        pofs=pofs, fix=fix, connect=connect, entr=suf_entr, mnpc=m_index
                    ) #[cite: 584, 591]
                    
                    self.means[m_index] = mean #[cite: 591]
                    m_index += 1

                else:
                    print(f"Bad ADDON    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n{line1}") #[cite: 592-593]
                    break

            except StopIteration:
                print("Unexpected EOF reading ADDONS.")
                break
            except Exception as e:
                # Catch-all matching Ada's Data_Error and others #[cite: 597-599]
                print(f"Data_Error: No further ADDONS read. Exception: {e}\nLast line: {line1}") #[cite: 597-598]
                break

        # Output summary parity #[cite: 593-595]
        print(f"ADDONS loading: {self.num_tackons}+{self.num_packons} TACKONS "
              f"{self.num_tickons}+{self.num_prefixes} PREFIXES "
              f"{self.num_suffixes} SUFFIXES") #[cite: 594-595]
def _parse_prefix_entry(self, line_iter: Iterator[str]) -> PrefixEntry:
        """
        Parses the Prefix entry line.
        Ada width: Part_Of_Speech_Type + 1 + Part_Of_Speech_Type
        Format: [Root_POS] [Target_POS]
        """
        line = next(line_iter)
        tokens = line.split()
        
        if len(tokens) < 2:
            raise ValueError(f"Malformed Prefix entry: {line}")
            
        root_pofs = PartOfSpeechType[tokens[0].upper()]
        target_pofs = PartOfSpeechType[tokens[1].upper()]
        
        return PrefixEntry(root=root_pofs, target=target_pofs)

def _parse_tackon_entry(self, line_iter: Iterator[str]) -> TackonEntry:
        """
        Parses the Tackon entry line.
        Ada width: Target_Entry_Io.Default_Width
        Format: [Target_POS] [Variant Data...]
        """
        line = next(line_iter)
        tokens = line.split()
        
        # TackonEntry is a wrapper around a TargetEntry
        target_entry = self._parse_target_entry_from_tokens(tokens)
        return TackonEntry(base=target_entry)

def _parse_suffix_entry(self, line_iter: Iterator[str]) -> SuffixEntry:
        """
        Parses the Suffix entry line.
        Ada width: POS + Key + Target_Entry + Key
        Format: [Root_POS] [Root_Key] [Target_POS] [Target Variant Data...] [Target_Key]
        """
        line = next(line_iter)
        tokens = line.split()
        
        if len(tokens) < 4:
            raise ValueError(f"Malformed Suffix entry: {line}")

        # 1. Pop the Root fields from the front
        root_pofs = PartOfSpeechType[tokens.pop(0).upper()]
        root_key = int(tokens.pop(0))
        
        # 2. Pop the Target Key from the end
        target_key = int(tokens.pop(-1))
        
        # 3. The remaining tokens in the middle belong to the TargetEntry
        target_entry = self._parse_target_entry_from_tokens(tokens)

        return SuffixEntry(
            root=root_pofs,
            root_key=root_key,
            target=target_entry,
            target_key=target_key
        )

def _parse_target_entry_from_tokens(self, tokens: List[str]) -> TargetEntry:
        """
        Helper method to deserialize the TargetEntry variant record.
        Consumes the remaining tokens based on the Part of Speech.
        """
        if not tokens:
            return TargetEntry(pofs=PartOfSpeechType.X)

        pofs_str = tokens.pop(0).upper()
        pofs = PartOfSpeechType[pofs_str]
        
        kwargs = {"pofs": pofs}

        try:
            # Map the remaining tokens to your specific Pydantic variant models.
            # (Note: Adjust field instantiation to match your exact Pydantic models)
            if pofs == PartOfSpeechType.N:
                # Format: [Declension] [Variant] [Gender]
                # kwargs["n"] = NounEntry(...) 
                pass
                
            elif pofs == PartOfSpeechType.V:
                # Format: [Conjugation] [Variant]
                # kwargs["v"] = VerbEntry(...)
                pass
                
            elif pofs == PartOfSpeechType.ADJ:
                # Format: [Declension] [Variant] [Comparison]
                # kwargs["adj"] = AdjectiveEntry(...)
                pass
                
            elif pofs in (PartOfSpeechType.PRON, PartOfSpeechType.PACK):
                # Format: [Declension] [Variant]
                # kwargs["pron"] = PronounEntry(...)
                pass
                
            elif pofs == PartOfSpeechType.NUM:
                # Format: [Declension] [Variant] [Sort]
                # kwargs["num"] = NumeralEntry(...)
                pass
                
        except IndexError:
            # Handles cases where the ADDONS file is truncated
            raise ValueError(f"Insufficient variant tokens for POS {pofs_str}")
            
        return TargetEntry(**kwargs)
# --- Public API Stub (.pyi) ---

"""
class AddonsPackage:
    def __init__(self): ...
    def load_addons(self, file_name: str) -> None: ...
    def subtract_tackon(self, word: str, item: TackonItem) -> str: ...
    def subtract_prefix(self, word: str, item: PrefixItem) -> StemType: ...
    def subtract_suffix(self, word: str, item: SuffixItem) -> StemType: ...
    def add_prefix(self, stem: StemType, item: PrefixItem) -> StemType: ...
    def add_suffix(self, stem: StemType, item: SuffixItem) -> StemType: ...
"""
