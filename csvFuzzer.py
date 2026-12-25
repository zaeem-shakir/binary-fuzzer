#!/usr/bin/env python3
from pwn import *
import signal
import os
import magic
import time
import csv
import copy
from pathlib import Path
import random

context.log_level = 'warn'

def test_payload(binary_path, payload, description=""):
    """Test a payload and detect crashes/memory corruption"""
    try:
        p = process(binary_path)
        p.sendline(payload)
        
        # Wait for process to finish
        try:
            output = p.recvall(timeout=1)
        except:
            output = b''
        
        # Get return code
        ret = p.poll(block=True)
        p.close()

        
        # Check for crash signals
        # Negative return codes indicate signals (SIGSEGV=-11, SIGABRT=-6, etc)
        if ret is not None:
            if ret == -11:  # SIGSEGV
                print(f"[CRASH - SIGSEGV] {description}")
                print(f"  Payload: {payload[:200]}")
                return True
            elif ret == -6:  # SIGABRT (heap corruption, double free, etc)
                print(f"[CRASH - SIGABRT] {description}")
                print(f"  Payload: {payload[:200]}")
                return True
            elif ret < 0:  # Other signals
                print(f"[CRASH - Signal {-ret}] {description}")
                print(f"  Payload: {payload[:200]}")
                # Write to output
                outDir = Path('fuzzer_output/')
                progName = Path(binary_path).name
                outFile = outDir / f"bad_{progName}.txt"
                
                payload_str = repr(payload)[2:-1]
                with outFile.open('a', encoding='utf-8', errors='ignore') as fh:
                    fh.write('Bytes input/payload: ' + payload_str + '\n')
                 
                return True 
    except Exception as e:
        print(f"[EXCEPTION] {description}: {e}")
        
    return False

def bitflipCSV(line):
    lineLen = len(line)
    rand = random.Random(time.time())
    b = bytearray(line)

    for i in range(lineLen):
        if line[i] == ord(','):
            continue
        if line[i] == ord('\n'):
            continue
        if rand.random() <= 0.5:
            bit = rand.randrange(8)
            b[i] ^= (1 << bit)
        #print(bytes(b))
    return bytes(b)

# Retrieve all the specified inputType file from example_inputs/
def exampleInput(inputType):
    # these example should be provided with binary
    inputPath = 'example_inputs/'
    files = os.listdir(inputPath)

    # cant assume type of input based on filename, soo magic (think of file cmd)
    csvInputs = []
    m = magic.Magic(mime=True)
    for f in files:
        filePath = os.path.join(inputPath, f)
        fileType = m.from_file(filePath)
        #print(fileType)

        # type will be in format of text/csv, application/json
        if fileType.endswith(inputType):
            csvInputs.append(filePath)
    
    #print(csvInputs)
    return csvInputs

def buildCSVPayload(csvList):
    csvStr = []
    for row in csvList:
        csvStr.append(",".join(str(x) for x in row))
    csv_string = "\n".join(csvStr) + "\n"
    return csv_string.encode("utf-8")

def addCSVRow(csvList, num):
    newCSV = csvList.copy()
    #print(newCSV)
    firstRow = newCSV[0]
    for i in range(num):
        newCSV.append(firstRow[:])

    return newCSV
    
def addCSVCol(csvList, num):
    newCSV = [row[:] for row in csvList]
    firstCol = newCSV[0][0]
    for row in newCSV:
        for i in range(num):
            row.append(firstCol)
    return newCSV

# what is main
def csvFuzzer(binary_file, example_file, extension, num_iterations):
    startTime = time.time()
    binary = binary_file
    inputsList = exampleInput('csv')
    # all dir should be built by run_fuzzer.sh

    
    # 
    for inputPath in inputsList:
        with open(inputPath, 'r') as f:
            csvReader = list(csv.reader(f))
            payload = buildCSVPayload(csvReader)
            test_payload(binary, payload)
            test_payload(binary, payload.strip())
 
            # Extending the rows
            for i in [10, 100, 200]:
                extendRows = addCSVRow(csvReader, i)
                payload = buildCSVPayload(extendRows)
                test_payload(binary, payload, 'test')
            # Extend the columns
            for i in [10, 100, 200]:        
                extendCols = addCSVCol(csvReader,i)
                payload = buildCSVPayload(extendCols)
                test_payload(binary, payload, 'test')
            # Extend both columns and rows
            for i in [10, 100, 200]:
                extendRows = addCSVRow(csvReader, i)
                extendCols = addCSVCol(extendRows,i)
                payload = buildCSVPayload(extendCols)
                test_payload(binary, payload,'test')
            
            # Mutations:
            # Bitflip
            csvInput = buildCSVPayload(csvReader)
            for i in range(num_iterations):
                mutated = bitflipCSV(csvInput)
                test_payload(binary, mutated, "bitflip")

    # Random cases (random bullshit go):
    # Testing empty payload
    test_payload(binary,b'', 'empty payload')

    test_payload(binary,b"'", 'testshit')


    finalTime = time.time() - startTime
    print(f"------{finalTime:.2f} seconds--------")
if __name__ == '__main__':
    csvFuzzer('binaries/csv1', '/example_inputs/csv1.csv', 'csv', 1000)
