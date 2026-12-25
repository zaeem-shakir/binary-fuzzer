import random
import string
import xml.etree.ElementTree as ET
import sys
import csv
# import pikepdf
import math, json
import signal
import time

    # Fuzz output is a list of dict
    crash_count = 0
    hang_count = 0
    total_runs = 0
    
    # Detecting the type of crash

    # Detecting code coverage

    # Avoiding overheads
    # Not creating files
    # In memory reset

    # Logging / statistic

    # Detect hangs and infinite loops

    if fuzz_output == None:
        print(f"No fuzzer output detected for {binary_file}: {fuzz_output}")
        return
    
    # print(fuzz_output)

    with open(f"../fuzzer_output/bad_{binary_file}.txt", "w") as report_file:
        
        for out in fuzz_output:
            
            total_runs += 1
            return_code = out.get("code")
            input_data = out.get("input")
            stderr = out.get("stderr")
            stdout = out.get("stdout")
            result_status = None

            # Detecting the type of crash
            if return_code == -11:
                result_status = f"stdout: {input_data}, stderr: SIGSEGV SEGMENTATION FAULT DETECTED\n"
                crash_count += 1
            elif return_code == -3:
                result_status = f"stdout: {input_data}, stderr: SIGABRT ABORT\n"
                crash_count += 1
            elif return_code != 0 and return_code != 1:
                result_status = f"stdout: {input_data}, stderr: {stderr}\n"
                crash_count += 1
            # else:
            #     print(f"Output from binary:\n{stdout}")
                
            if result_status:
                report_file.write(result_status)
    
    total_time = colour.green + str(round(time.time() - start_time, 6)) + "s" + colour.end
    crashes = colour.red + str(crash_count) + colour.end
    runs = colour.blue + str(total_runs) + colour.end
    print(f"Runtime: {total_time}")
    print(f"Runs: {runs}")
    print(f"Crashes found: {crashes}\n")
    
    return