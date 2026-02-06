# Student Result Analysis: PDF Data Extraction

## Project Description
This project provides a robust solution for extracting structured student result data from large, semi-structured PDF documents. Specifically designed to handle university examination results that are presented in a layout-based format, it converts multi-page PDFs into a clean, queryable CSV format. The core challenge addressed is the conversion of visually formatted PDF data into a machine-readable structure, overcoming the limitations of standard text extraction methods.

## Features
*   **PDF to Text Conversion:** Utilizes `pdftototext` with layout preservation to accurately convert PDF pages into text, maintaining the original columnar structure.
*   **Intelligent Data Parsing:** Employs regular expressions and fixed-width string slicing to identify and extract key information:
    *   Student Seat Numbers
    *   Student Names
    *   College Information (e.g., "J.S.M. ALIBAG")
    *   Course Codes and Names
    *   Theory External Marks
    *   Theory Internal Marks
    *   Placeholder for Practical Marks
*   **Multi-Page Processing:** Capable of iterating through and processing hundreds of pages from a single PDF document.
*   **CSV Output:** Compiles all extracted student records into a single, structured CSV file for easy analysis and database integration.

## Requirements

### Software
*   **Python 3.x:** The primary programming language.
*   **`pdftotext` utility:** Part of the Poppler PDF rendering library.
    *   On Debian/Ubuntu: `sudo apt-get install poppler-utils`
    *   On macOS: `brew install poppler`
    *   On Windows: You might need to download and install Poppler for Windows and add its `bin` directory to your system's PATH.

### Python Libraries
The `final_parser.py` script uses only built-in Python libraries:
*   `re` (for regular expressions)
*   `csv` (for CSV file handling)
*   `subprocess` (for running external commands like `pdftotext`)
*   `os` (for operating system interactions, like file deletion)

No external `pip` packages are required.

## Usage

1.  **Place your PDF:** Ensure your target PDF file (e.g., `1S00195 B.Sc. (COMPUTER SCIENCE)(SEM V)(CBCGS)(REVISED) .pdf`) is in the same directory as `final_parser.py` or update the `pdf_filename` variable within `final_parser.py` to its correct path.
2.  **Configure:**
    *   Open `final_parser.py`.
    *   Update the `pdf_filename` variable to match your input PDF.
    *   Adjust `total_pages` to the total number of pages in your PDF. This is crucial for correct iteration.
3.  **Run the script:**
    ```bash
    python final_parser.py
    ```
4.  **Monitor Progress:** The script will print progress updates to the console, indicating which page it's currently processing.
5.  **Access Output:** Once completed, a `final_student_data.csv` file will be generated in the same directory, containing all the extracted student result records.

### Example Workflow (assuming the provided PDF name)

```bash
# 1. Ensure pdftotext is installed
#    (e.g., sudo apt-get install poppler-utils)

# 2. Place "1S00195 B.Sc. (COMPUTER SCIENCE)(SEM V)(CBCGS)(REVISED) .pdf"
#    in the project directory.

# 3. Run the parser
python final_parser.py

# 4. A new file named "final_student_data.csv" will be created.
```

## Project Structure

```
.
├── final_parser.py                 # Main script for PDF data extraction and parsing.
├── Data_Extraction_Process.ipynb   # Jupyter notebook documenting the development process and methodology.
├── clean_comments.py               # Utility script for cleaning comments in final_parser.py.
├── your_input_file.pdf             # Example: 1S00195 B.Sc. (COMPUTER SCIENCE)...pdf (your input PDF)
└── final_student_data.csv          # Generated output CSV file (after running final_parser.py)
```

## Contributing
Contributions are welcome! Please feel free to fork the repository, open issues, or submit pull requests.

## License
This project is open-sourced under the MIT License. See the LICENSE file for more details.
