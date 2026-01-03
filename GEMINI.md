# GEMINI.md

## Project Overview

This project is a Python script designed to extract tabular data from PDF files. Specifically, it seems tailored to extract information about government support for municipalities from a specific format of government resolution documents.

The script identifies the start of the relevant table using a unique marker text, then parses the subsequent lines to extract the serial number, municipality name, and the amount of support. The purpose of the support is hardcoded and added to each row of the output.

The primary technologies used are Python and the `pypdf` library for PDF processing.

## Building and Running

### Prerequisites

The project requires Python 3 and the `pypdf` library. You can install the dependency using uv:

```bash
uv pip install pypdf
```

### Running the script

The script is executed from the command line. The only mandatory argument is the path to the input PDF file.

#### Basic Usage

To run the script and save the output to a file, you can now use the `--output` argument:

```bash
python extract.py imports/MK_25_162_x.pdf --output results/tabla.csv
```

If you omit the `--output` argument, the script will print the CSV data to the standard output.

#### Advanced Usage (Customization)

The script's behavior can be customized with the following optional arguments:

*   `--output <fájl_útvonal>`: Specifies the path for the output CSV file.
*   `--marker "<szöveg>"`: Defines the unique text that marks the beginning of the table in the PDF.
*   `--tablecols "<oszlop1>,<oszlop2>,..."`: Defines the column headers for the output CSV. This is a comma-separated list of column names. The columns "Index" and "Amount" are mandatory. The script will try to fill the columns between "Index" and "Amount" with the text found in the corresponding part of the line.

**Example with custom parameters:**

```bash
python extract.py "sajat_bekerites.pdf" \
  --output "eredmenyek/sajat_tablam.csv" \
  --marker "Ez a táblázat kezdete" \
  --tablecols "Index,Termék,Mennyiség,Ár"
```


## Development Conventions

*   **Input Files:** PDF files to be processed should be placed in the `imports` directory.
*   **Output Files:** The resulting CSV files are typically saved in the `results` directory.
*   **Virtual Environment:** The `.gitignore` file is configured to ignore the `.venv` directory, which indicates that a virtual environment should be used for development to manage dependencies.
*   **Jupyter Notebook:** The `extract_table.ipynb` notebook appears to be used for development, testing, and experimentation with the extraction logic in a more interactive way.
