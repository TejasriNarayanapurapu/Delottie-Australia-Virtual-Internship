import argparse
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime

# --------------------------
# Helper: Convert ISO to milliseconds
# --------------------------
def iso_to_millis(iso_str):
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return int(dt.timestamp() * 1000)


# --------------------------
# Normalize data-1.json format
# --------------------------
def normalize_data1(data):
    result = []
    for item in data:
        result.append({
            "timestamp": item["timestamp"],
            "device": item["device_id"],
            "temperature": item["temp"],
            "humidity": item["hum"]
        })
    return result


# --------------------------
# Normalize data-2.json format
# --------------------------
def normalize_data2(data):
    result = []
    for item in data:
        result.append({
            "timestamp": iso_to_millis(item["time"]),
            "device": item["device"],
            "temperature": float(item["temperature"]),
            "humidity": float(item["humidity"])
        })
    return result


# --------------------------
# File Readers
# --------------------------
def read_json(filename):
    with open(filename, "r") as f:
        return json.load(f)

def read_csv(filename):
    with open(filename, newline="") as f:
        return list(csv.DictReader(f))

def read_xml(filename):
    tree = ET.parse(filename)
    root = tree.getroot()
    result = []
    for entry in root.findall("entry"):
        data = {child.tag: child.text for child in entry}
        result.append(data)
    return result


# --------------------------
# File Writers
# --------------------------
def write_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

def write_csv(filename, data):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

def write_xml(filename, data):
    root = ET.Element("data")
    for item in data:
        entry = ET.SubElement(root, "entry")
        for key, value in item.items():
            child = ET.SubElement(entry, key)
            child.text = str(value)
    tree = ET.ElementTree(root)
    tree.write(filename)


# --------------------------
# Main Conversion Logic
# --------------------------
def convert(input_file, input_format, output_file, output_format):
    # Read file
    if input_format == "json":
        data = read_json(input_file)
    elif input_format == "csv":
        data = read_csv(input_file)
    elif input_format == "xml":
        data = read_xml(input_file)
    else:
        raise ValueError("Unsupported input format")

    # Normalize if needed
    if input_file == "data-1.json":
        data = normalize_data1(data)
    elif input_file == "data-2.json":
        data = normalize_data2(data)

    # Write file
    if output_format == "json":
        write_json(output_file, data)
    elif output_format == "csv":
        write_csv(output_file, data)
    elif output_format == "xml":
        write_xml(output_file, data)
    else:
        raise ValueError("Unsupported output format")


# --------------------------
# Sample Generators
# --------------------------
def run_demo():
    sample_data = [
        {"timestamp": 1620000000000, "device": "A1", "temperature": 25.5, "humidity": 40},
        {"timestamp": 1620000005000, "device": "A2", "temperature": 26.2, "humidity": 42}
    ]
    write_json("demo.json", sample_data)
    write_csv("demo.csv", sample_data)
    write_xml("demo.xml", sample_data)
    print("✅ Demo files created: demo.json, demo.csv, demo.xml")

def create_samples():
    # IMPLEMENT: Create data-1.json with timestamp in milliseconds
    sample1 = [
        {"timestamp": 1620000000000, "device_id": "A1", "temp": 25.5, "hum": 40},
        {"timestamp": 1620000005000, "device_id": "A2", "temp": 26.2, "hum": 42}
    ]
    # IMPLEMENT: Create data-2.json with ISO timestamp format
    sample2 = [
        {"time": "2021-05-03T12:00:00Z", "device": "A1", "temperature": 25.5, "humidity": "40"},
        {"time": "2021-05-03T12:00:05Z", "device": "A2", "temperature": 26.2, "humidity": "42"}
    ]
    write_json("data-1.json", sample1)
    write_json("data-2.json", sample2)
    
    # Create the target result format for reference
    result_sample = [
        {"timestamp": 1620000000000, "device": "A1", "temperature": 25.5, "humidity": 40},
        {"timestamp": 1620000005000, "device": "A2", "temperature": 26.2, "humidity": 42}
    ]
    write_json("data-result.json", result_sample)
    print("✅ Sample files created: data-1.json, data-2.json")


# --------------------------
# Argument Parser
# --------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Telemetry Data Converter")
    parser.add_argument("-i", "--input", help="Input file name")
    parser.add_argument("-o", "--output", help="Output file name")
    parser.add_argument("--input-format", choices=["json", "csv", "xml"], help="Input format")
    parser.add_argument("--output-format", choices=["json", "csv", "xml"], help="Output format")
    parser.add_argument("--demo", action="store_true", help="Run demo conversion")
    parser.add_argument("--create-samples", action="store_true", help="Create sample data files")
    return parser.parse_args()


# --------------------------
# Main Entry Point
# --------------------------
def main():
    args = parse_args()

    if args.demo:
        run_demo()
        return

    if args.create_samples:
        create_samples()
        return

    if args.input and args.output and args.input_format and args.output_format:
        convert(args.input, args.input_format, args.output, args.output_format)
        print(f"✅ Converted {args.input} ({args.input_format}) → {args.output} ({args.output_format})")
    else:
        print("⚠️  Invalid arguments. Use --help to see usage examples.")


if __name__ == "__main__":
    main()
