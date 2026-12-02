import sys
from pathlib import Path
from typing import TextIO

from ..inflections_package import (
    PartOfSpeechType, ComparisonType, GenderType
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry
from ..dictionary_package.latin_utils_dictionary_package_part_entry_io import PartEntry, PartEntryIOService

MAX_STEM_SIZE = 18
NULL_STEM_TYPE = " " * MAX_STEM_SIZE
ZZZ_STEM = "zzz" + " " * (MAX_STEM_SIZE - 3)

def is_vowel(c: str) -> bool:
    return c.lower() in ('a', 'e', 'i', 'o', 'u')

def has_punctuation(s: str) -> bool:
    s = s.rstrip()
    for char in s:
        if not ('a' <= char.lower() <= 'z') and char != ' ':
            return True
    return False

def bk(s: str) -> bool:
    return s == NULL_STEM_TYPE or not s.strip()

def length(st: str) -> int:
    return len(st.strip())

class CheckTool:
    def __init__(self):
        self.line_number = 0
        self.error_count = 0
        self.s_line = ""

    def prob(self, output: TextIO, message: str, pt: PartEntry):
        self.error_count += 1
        output.write(f"LINE{self.line_number}  {message}  \n")
        # In a full implementation, PartEntryIOService.put_to_file(output, pt) would be called here
        output.write(f"{self.s_line.rstrip()}\n")

    def verify_stems(self, output: TextIO, de: DictionaryEntry):
        sts = de.stems
        pt = de.part

        # -- Process parts
        if pt.pofs == PartOfSpeechType.N and pt.n:
            decl = pt.n.declension
            gender = pt.n.gender

            # -- Check that there are two and only two stems for a noun
            if (bk(sts[0]) or bk(sts[1]) or not bk(sts[2]) or not bk(sts[3])) and not (
                decl.which == 9 and decl.var in (9, 8)
            ):
                self.prob(output, "  EXPECTED  exactly 2  NOUN STEMS", pt)

            # -- Check that the stems are the same when expected
            if (decl.which, decl.var) in ((1, 1), (2, 1), (2, 2), (4, 1), (5, 1)):
                if sts[0] != sts[1] and (sts[0] != ZZZ_STEM and sts[1] != ZZZ_STEM):
                    self.prob(output, "  EXPECTED IDENTICAL NOUN STEMS", pt)

            # -- Check that the stems progress as expected
            if decl.which == 1 and decl.var == 2 and (sts[0] != ZZZ_STEM or sts[1] != ZZZ_STEM):
                if length(sts[0]) >= 3 and sts[0][length(sts[0])-1] != 'r' and sts[1][length(sts[1])-1] != 'r':
                    self.prob(output, "  EXPECTED  r and r   (1, 2)  NOUN STEMS", pt)

            # -- Check that N 2 4 has the 'i's
            if decl.which == 2 and decl.var == 4:
                if length(sts[0]) >= 3 and (
                    (sts[0] != ZZZ_STEM and sts[0][length(sts[0])-1] != 'i') or
                    (sts[1] != ZZZ_STEM and sts[1][length(sts[1])-1] != 'i')
                ):
                    self.prob(output, "  EXPECTED  i and i   (2, 4)  NOUN STEMS", pt)

            # -- N 3 1
            # -- Check N 3 1 er is M/C
            if decl.which == 3 and decl.var == 1:
                if length(sts[0]) >= 3 and sts[0][length(sts[0])-2:length(sts[0])] == "er" and gender not in (GenderType.M, GenderType.C):
                    self.prob(output, "  EXPECTED  -er M/C for  N 3 1 NOUN STEMS", pt)

            # -- Check er -> er
            if decl.which == 3 and decl.var == 1 and gender == GenderType.M:
                if length(sts[0]) >= 3 and sts[0][length(sts[0])-2:length(sts[0])] == "er":
                    if sts[1][length(sts[1])-2:length(sts[1])] != "er" or sts[0][:length(sts[0])-2] != sts[1][:length(sts[1])-2]:
                        self.prob(output, "  EXPECTED  er -> er   N 3 1 NOUN STEMS", pt)

            # -- Check N 3 1 or is M
            if decl.which == 3 and decl.var == 1:
                if length(sts[0]) >= 3 and sts[0][length(sts[0])-2:length(sts[0])] == "or" and gender != GenderType.M:
                    self.prob(output, "  EXPECTED  -or M for  N 3 1 NOUN STEMS", pt)

            # -- Check or -> or
            if decl.which == 3 and decl.var == 1 and gender == GenderType.M:
                if length(sts[0]) >= 3 and sts[0][length(sts[0])-2:length(sts[0])] == "or":
                    if sts[1][length(sts[1])-2:length(sts[1])] != "or" or sts[0][:length(sts[0])-2] != sts[1][:length(sts[1])-2]:
                        self.prob(output, "  EXPECTED  or -> or   and S1=S2   N 3 1 NOUN STEMS", pt)

            # -- Check N 3 GENDER
            if decl.which == 3 and decl.var == 1 and gender == GenderType.N:
                self.prob(output, "  EXPECTED  N 3 1 not to be N", pt)
            elif decl.which == 3 and decl.var == 2 and gender != GenderType.N:
                self.prob(output, "  EXPECTED  N 3 2  to be N", pt)

        elif pt.pofs == PartOfSpeechType.ADJ and pt.adj:
            decl = pt.adj.declension
            co = pt.adj.comparison

            # -- Can only check consistency if more than one stem, CO /= COMP | SUPER
            if co in (ComparisonType.Pos, ComparisonType.X) and decl.which != 9:
                # -- Check that the stems are the same when expected
                if (decl.which == 3 and decl.var == 2) or (decl.which == 3 and decl.var == 3 and sts[0][length(sts[0])-1] != 'r'):
                    if sts[0] != ZZZ_STEM and sts[1] != ZZZ_STEM and sts[0] != sts[1]:
                        self.prob(output, "  EXPECTED IDENTICAL ADJ STEMS", pt)

                # -- Check that the stems progress as expected
                if decl.which == 1 and decl.var == 2:
                    if length(sts[0]) >= 3 and sts[0][length(sts[0])-1] != 'r' and sts[1][length(sts[1])-1] != 'r':
                        self.prob(output, "  EXPECTED  r and r   (1, 2)  ADJ STEMS", pt)

            # -- General ADJ things
            # -- Check that ADJ 9 is POS
            if decl.which == 9 and co != ComparisonType.Pos:
                self.prob(output, "  EXPECTED  ADJ 9 to be POS", pt)

            # -- Check that there are two and only two stems if POS
            if co == ComparisonType.Pos and decl.which != 9:
                if sts[2] != NULL_STEM_TYPE or sts[3] != NULL_STEM_TYPE:
                    self.prob(output, "  EXPECTED  exactly 2  POS ADJ  STEMS", pt)

            # -- Check that COMP ends in i, mostly
            if co == ComparisonType.X:
                if sts[2] != NULL_STEM_TYPE and sts[2] != ZZZ_STEM:
                    if sts[2][length(sts[2])-1] != 'i':
                        self.prob(output, "  EXPECTED  ADJ  STEM 3 to end in 'i'", pt)

        elif pt.pofs == PartOfSpeechType.ADV and pt.adv:
            co = pt.adv.comparison
            # -- Can only check consistency if more than one stem, CO /= COMP | SUPER
            if co in (ComparisonType.Pos, ComparisonType.X):
                # -- Check that there are two and only two stems if POS
                if co == ComparisonType.Pos and (sts[1] != NULL_STEM_TYPE or sts[2] != NULL_STEM_TYPE):
                    self.prob(output, "  EXPECTED  exactly 1  POS ADV  STEM ", pt)

            # -- Check that COMP  ends in ius, mostly
            if co == ComparisonType.X and sts[1] != NULL_STEM_TYPE and sts[1] != ZZZ_STEM:
                if sts[1][length(sts[1])-3:length(sts[1])] != "ius":
                    self.prob(output, "  EXPECTED  ADV  STEM 2 to end in 'ius'", pt)

        elif pt.pofs == PartOfSpeechType.V and pt.v:
            con = pt.v.con
            # -- Check that V 9 9 has only one stem
            if con.which == 9 and con.var == 9:
                if sts[1] != NULL_STEM_TYPE or sts[2] != NULL_STEM_TYPE or sts[3] != NULL_STEM_TYPE:
                    self.prob(output, "  EXPECTED  exactly 1  V (9, 9)  STEM ", pt)
            else:
                # -- Check to see no first verb stem has lingering 'o'
                if sts[0][length(sts[0])-1] == 'o':
                    self.prob(output, "  EXPECTED VERB not to have -o 1st stem", pt)
                
                # -- Check that the last 2 verb stems progress as expected
                if con.which == 1 and con.var == 1 and sts[2] != ZZZ_STEM and sts[3] != ZZZ_STEM:
                    if length(sts[2]) >= 3 and sts[2][length(sts[2])-2:length(sts[2])] == "av":
                        if sts[3][length(sts[3])-2:length(sts[3])] != "at":
                            self.prob(output, "  EXPECTED  (1, 1) 3/4  av -> at   VERB STEMS", pt)

        # -- Catch others
        if pt.pofs in (PartOfSpeechType.N, PartOfSpeechType.ADJ):
            if length(sts[0]) >= 3 and sts[0][length(sts[0])-1] == 'u' and is_vowel(sts[1][length(sts[1])-2]):
                self.prob(output, "  CHECK for terminal u or v      ", pt)

    def process_file(self, in_filepath: str, out_filepath: str):
        print("Takes a DICTLINE form named CHECK.IN, analyzes for possible errors, and produces a report CHECK.OUT")
        try:
            with open(in_filepath, 'r') as infile, open(out_filepath, 'w') as outfile:
                for line in infile:
                    self.s_line = line.ljust(400)
                    self.line_number += 1
                    
                    if self.s_line[18] != ' ' or self.s_line[37] != ' ' or self.s_line[56] != ' ' or self.s_line[75] != ' ' or self.s_line[101] != ' ':
                        self.error_count += 1
                        outfile.write(f"LINE{self.line_number}\n      BLANKS not in right place\n{self.s_line.rstrip()}\n")
                    
                    de = DictionaryEntry()
                    # Python slicing translation matching Ada offsets
                    st1 = self.s_line[0:MAX_STEM_SIZE].ljust(MAX_STEM_SIZE)
                    st2 = self.s_line[MAX_STEM_SIZE+1:2*MAX_STEM_SIZE+1].ljust(MAX_STEM_SIZE)
                    st3 = self.s_line[2*MAX_STEM_SIZE+2:3*MAX_STEM_SIZE+2].ljust(MAX_STEM_SIZE)
                    st4 = self.s_line[3*MAX_STEM_SIZE+3:4*MAX_STEM_SIZE+3].ljust(MAX_STEM_SIZE)
                    
                    for st in [st1, st2, st3, st4]:
                        if has_punctuation(st):
                            outfile.write(f"LINE{self.line_number}\n   Offset or Punctuation in line      \n{self.s_line[:4*MAX_STEM_SIZE+3]}\n")

                    try:
                        # Extract PartEntry and meaning based on fixed positions
                        pt_str = self.s_line[4*MAX_STEM_SIZE+4:]
                        pt_obj, _ = PartEntryIOService.get_from_string(pt_str)
                        mean_str = self.s_line[110:110+80]

                        # Reconstruct the entry for validation
                        de = DictionaryEntry(stems=[st1, st2, st3, st4], part=pt_obj, mean=mean_str)
                        self.verify_stems(outfile, de)
                    except Exception as e:
                        outfile.write(f"LINE{self.line_number}\n      Exception: {str(e)}\n{self.s_line.rstrip()}\n")

                outfile.write("\n\n\n")
                outfile.write(f"Number of entries = {self.line_number}\n")
                outfile.write(f"Number of errors  = {self.error_count}\n")
                ratio = self.line_number / self.error_count if self.error_count > 0 else 0
                outfile.write(f"Ratio             = 1 : {ratio:.2f}\n")
                
                print(f"Number of entries = {self.line_number}")
                print(f"Number of errors  = {self.error_count}")
                print(f"Ratio             = 1 : {ratio:.2f}")

        except FileNotFoundError:
            print(f"No {in_filepath} file to process")

if __name__ == "__main__":
    tool = CheckTool()
    tool.process_file("CHECK.IN", "CHECK.OUT")