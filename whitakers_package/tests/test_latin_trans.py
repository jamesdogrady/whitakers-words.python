import pytest
import subprocess

# Path to the executable you are testing
EXECUTABLE = "bin/words"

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
    #f1=open("whitakers_package/tests/latin_parse.txt","r")
    f1=open("whitakers_package/tests/results.txt","r")
    in_output=False;
    out_lines=[]
    opt_line=""
    optional=True
    for i in f1 :
        t=i.rstrip();
        if ( len(t) == 0 ) :
            if ( in_output) :
                if optional :
                    test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=pytest.mark.optional))
                else :
                    test_cases.append(pytest.param(word.split(),out_lines,id=word))
                in_output=False;
        else :
            if  t[0] == '"' and t[-1] == '"' :
                if ( in_output) :
                    if optional :
                        test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=pytest.mark.optional))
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
                            optional=True;
                        else:
                            optional=False
                    else :
                        out_lines.append(t);
    print("Test_Cases",test_cases)
    if ( in_output) :
        if optional :
            test_cases.append(pytest.param(word.split(),out_lines,id=word,marks=pytest.mark.optional))
        else :
            test_cases.append(pytest.param(word.split(),out_lines,id=word))
    return test_cases


def compare_output(expected,actual) :
    ret_code=True;
    # strip blank lines from acutal
    t=actual.split("\n")
    n=[]
    for i in t :
        if i.strip() != "" :
            n.append(i.strip())

    l=len(expected)
    check_output=n[-l:];
    idx=0;
    results=""
    while  idx  < l :
        cleaned_s= " ".join(check_output[idx].split())
        cleaned_e= " ".join(expected[idx].split())
        if  cleaned_s == cleaned_e :
            results += "M: "+  cleaned_e + "\n"
        else :
            results += "D: "+ cleaned_e + "!=" + cleaned_s + "\n"
            ret_code = False;
        idx += 1
    print(results)
    assert ret_code




@pytest.mark.parametrize("arg, expected_output", generate_test_cases())
def test_executable_output(arg, expected_output):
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
    assert result.returncode == 0, f"Process failed with stderr: {result.stderr}"
    compare_output(expected_output,result.stdout)

    '''
    print(arg)
    print(command)
    #print(result.stdout)
    compare_output(expected_output,results.stdout);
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
