# Start from a default ubuntu image.
FROM python:3.9-slim
# FROM ubuntu:22.04

# Copy/Compile my fuzzer
# COPY fuzzer /
# COPY requirements.txt /

COPY main.py /
COPY scramble_json.py /
COPY csvFuzzer.py /
COPY binaries/ /binaries/
COPY example_inputs/ /example_inputs/
RUN mkdir -p /fuzzer_output && chmod 777 /fuzzer_output
RUN apt-get update && apt-get install -y libmagic1
RUN pip install python-magic==0.4.27
RUN pip install pwntools==4.15.0
# RUN pip install -r requirements.txt

RUN chmod +x /binaries/*

# Run it.
CMD ["python3", "main.py"]

# COPY  ./fuzzer_output/* ./fuzzer_output
