<u><h3>How your fuzzer works</h3></u>

First installation with
```
./run_fuzzer.sh
```

Run docker with
```
docker run fuzzer-image
```

CSV:
How your fuzzer works
- The CSV fuzzer calls exampleInput() that takes in argument of a input type and searches all the valid corresponding input type in the example_inputs directory.
- It parses the txt file by CSV.reader (import csv) into list.
- Program has function that copies copies the first row that appends to end of CSV or first column that appends to every row's last column. To test how program responds after big number of columns and rows.
- When the program needs to send payload, it'll convert the csv to bytes buildCSVPayload(csvList).
- Then it tries the sample inputs and the strategies below
- If detected a valid crash (other than abort), it'll write to fuzzer_output/bad_{prog}.txt

Different mutation strategies:
- bitflip mutation: Randomly bit flips on the example inputs value of CSV.
- Increase the rows, Increase the columns and Increase both the rows and columns.
- Checks empty payload output.
- Strips the newline on payload

Harness
- Each payload is ran to the function 'test_payload(binary_path, payload, description="")' the function calls the binary file and sends the payload. Upon on valid crash (not abort and signal < 0), it'll record that and write to fuzzer output.

What kinds of bugs your fuzzer can find
- Row and column expansion that cause memory corruption.
- Invalid parsing in the value of the csv field from bitflip.
- Missing or invalid newline.

What improvements can be made to your fuzzer
- The function for row/column expansion is just copying the first value and appending it. The fuzzer isn't creating new value or mutating these values, so need to add functionality to mutate those values.
- The fuzzer doesn't generate any input on it's own, could possibly add functionality that generate random data.
- The fuzzer doesn't have any cocurrency capabilities, so it'll be slow with large example inputs.
- The fuzzer doesn't have much mutation strategy, need to implement more like number swap.

JSON:

Mutation strategies:
The deep_noise() function is a recursive mutator that changes values based on their data type:
- Dictionaries: It goes through all key-value pairs and may change some values or add new ones. The new values are kept simple (like big integers, None, inf, or nan)    rather than deeply nested data.
- Lists: It mutates list elements, adds a few large or unusual values (long strings, big numbers, or base64 binary blobs), and sometimes removes random items.
- Numbers: These are replaced with extreme or random values such as very large integers, negatives, or inf/nan.
- Strings: Strings may be extended with long repeated characters, random bytes, or converted to empty strings.
- Other types: Occasionally replaced with simple values like True, False, or None.
