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
import subprocess

# Path to the executable you are testing
# we don't set the path here so we know we are using the officially installed executable which may vary by setup.
EXECUTABLE = "words"

# Test data: list of tuples containing (argument, expected_output_substring)
TEST_CASES = [
        pytest.param(["ego"], ["ego                  PRON   5 1 NOM S C","[XXXAX]","I, me (PERS); myself (REFLEX);"],id="ego"),
        pytest.param(["adeste"],["ades.te              V      7 3 PRES ACTIVE  IMP 2 P      Early"," adedo, adesse, -, -  V TRANS   [XXXCO]","eat up, eat into/away at, nibble, squander; wear down, exhaust; erode;","ad.este              V      5 1 PRES ACTIVE  IMP 2 P","adsum, adesse, adfui, adfuturus  V   [XXXAO]","adsum, adesse, arfui, arfuturus  V   [BXXCS]    Early"," assum, adesse, affui, affuturus  V   [XXXAO]","be near, be present, be in attendance, arrive, appear; aid (w/DAT);"],id="adeste")
]

#TEST_CASES = [ ["ego",["ego  ["ego                  PRON   5 1 NOM S C","[XXXAX]","I, me (PERS); myself (REFLEX)"]
#                PRON   5 1 NOM S C","[XXXAX]","I, me (PERS); myself (REFLEX)"]
#]

#[I, me (PERS); myself (REFLEX);]
#[I, me (PERS); myself (REFLEX)
#[ego                   PRON 5 1          NOM S C]
#[ego                  PRON   5 1 NOM S C]

def generate_test_cases()  :
    test_cases =[]
    f1=open("tests/results.txt","r")
    in_output=False;
    out_lines=[]
    opt_line=""
    test_mark=None
    for i in f1 :
        t=i.rstrip();
        if ( len(t) == 0 ) :
            if ( in_output) :
                if test_mark :
                    test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=test_mark))
                else :
                    test_cases.append(pytest.param(word.split(),out_lines,id=word))
                in_output=False;
        else :
            if  t[0] == '"' and t[-1] == '"' :
                if ( in_output) :
                    if test_mark :
                        test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=test_mark))
                    else :
                        test_cases.append(pytest.param(word.split(),out_lines,id=word))
                    in_output=False;
                word=t[1:-1];
                out_lines=[]
                in_output=True;
                optline=""
            else :
                if ( in_output ) :
                    if ( optline == "" ) :
                        optline=t
                        print(t)
                        if optline == "OPTIONAL" :
                            test_mark = pytest.mark.optional
                        else :
                            if optline == "FAILED" :
                                test_mark = pytest.mark.failed
                            else :
                                test_mark = None
                    else :
                        out_lines.append(t);
    print("Test_Cases",test_cases)
    if ( in_output) :
        if test_mark :
            test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=test_mark))
        else :
            test_cases.append(pytest.param(word.split(),out_lines,id=word))
    return test_cases


def compare_output(request,word,expected,actual) :
    ret_code=True;
    # strip blank lines from acutal
    t=actual.split("\n")
    n=[]
    for i in t :
        if i.strip() != "" :
            n.append(i.strip())

    l=len(expected)
    # note that our implementation doesn't trim as much as the ADA.  Want to detect this and handle it now.
    missing_asterisk = False;
    if expected[-1] == "*" :
        if n[-1] != "*" :
            ret_code=False
            missing_asterisk = True
            # we add it back for the comparison.
            n.append("*")
            print("Error:  python did not detect *");
    check_output=n[-l:];
    idx=0;
    results=""
    asterisk_only=True
    while  idx  < l :
        cleaned_s= " ".join(check_output[idx].split())
        cleaned_e= " ".join(expected[idx].split())
        if  cleaned_s == cleaned_e :
            if ( missing_asterisk and  idx == l -1) :
                results += "D: * != []"
            else:
                results += "M: "+  cleaned_e + "\n"
        else :
            results += "D: "+ cleaned_e + "!=" + cleaned_s + "\n"
            asterisk_only= False;
            ret_code = False;
        idx += 1
    print("Comparing output for word ",word)
    if ( ret_code ) :
        request.node.match_type="exact"

    if ( ret_code == False and missing_asterisk and asterisk_only ) :
        request.node.match_type="asterisk"
        ret_code=True;

    assert ret_code




@pytest.mark.parametrize("arg, expected_output", generate_test_cases())
def test_executable_output(request,arg, expected_output):
    # Split arguments if your arg string contains multiple words (e.g., "-n 5")
    # For robust splitting of command line arguments, use shlex.split(arg)
    command=[]
    command.append(EXECUTABLE);
    command.extend(arg);


    # Run the process
    # capture_output=True captures stdout and stderr
    # text=True decodes the output from bytes to a string
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    # Optional: Verify the process exited successfully
    print(command,result.stderr,result.stdout)
    assert result.returncode == 0, f"Process failed with stderr: {result.stderr}"
    compare_output(request,arg,expected_output,result.stdout)

    '''
    print(arg)
    print(command)
    #print(result.stdout)
    compare_output(expected_output,results.stdout,request);
    t=result.stdout.split("\n")
    l=len(expected_output)
    expected_output.reverse()
    # blank line check in output.
    t.reverse() 
    # remove blank lines
    i=0;
    # you'll need to strip expected output since we do that for test output.
    while (t[i].strip() == "" ) :
        print("Remove blank line",i);
        i=i+1;

    our_output=t[i:i+l]
    #our_output.sort()
    #expected_output.sort()
    print("expected: ",expected_output);
    print("results",our_output)
    res_idx=0;
    exp_idx = 0;
    while (exp_idx < l ) :
        s = our_output[res_idx].strip()
        print(s,res_idx)
        if ( s == "" ) :
            res_idx = res_idx + 1
        else :
            cleaned_s= " ".join(s.split())
            cleaned_e= " ".join(expected_output[exp_idx].split())
            print("["+cleaned_s + "][" + cleaned_e +"]")
            assert cleaned_s == cleaned_e
            res_idx = res_idx + 1
            exp_idx = exp_idx + 1
    '''
