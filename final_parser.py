
# Import necessary libraries
import re  # For using regular expressions to find patterns in text
import csv  # For creating and writing to CSV files
import subprocess  # For running external commands (like pdftotext)
import os  # For interacting with the operating system (like deleting files)

def parse_course_lines(text):
    """
    Parses the text of a single page to find the mapping between Roman numerals
    (e.g., 'I', 'II', 'III') and the full course details (course code and name).

    Args:
        text (str): The full text content of a PDF page.

    Returns:
        dict: A dictionary where keys are Roman numerals (e.g., "I") and values are
              tuples containing the course code and cleaned course name.
              Example: {"I": ("USCS501", "Game Programming")}
    """
    # Create an empty dictionary to store the course mappings
    course_map = {}
    
    # Define a regular expression to find all course definitions on the page.
    # It looks for the pattern: "COURSE [ROMAN]" : [CODE] : [NAME]
    # - COURSE\s+([IVXLC]+)\s*:  - Matches "COURSE", one or more spaces, captures the Roman numeral, and matches the colon.
    # - (USCS\d+[A-Z]?)\s*:       - Captures the course code (e.g., "USCS501") and matches the colon.
    # - (.*?)                      - Non-greedily captures the course name.
    # - (?=\s*COURSE\s+[IVXLC]+\s*:|$) - This is a lookahead. It stops matching the name when it sees the start of the next course definition or the end of the line.
    pattern = re.compile(r"COURSE\s+([IVXLC]+)\s*:(USCS\d+[A-Z]?)\s*:(.*?)(?=\s*COURSE\s+[IVXLC]+\s*:|$)")
    
    # Find all occurrences of the pattern in the page text
    matches = pattern.finditer(text)
    
    # Loop through each match found
    for match in matches:
        # Extract the captured groups: Roman numeral, course code, and course name
        roman, code, name = match.groups()
        
        # The raw course name might have extra colons or whitespace; clean it up.
        cleaned_name = re.sub(r'\s*:\s*', '', name).strip()
        
        # Store the mapping in the dictionary.
        # .strip() removes any leading/trailing whitespace from the keys and values.
        course_map[roman.strip()] = (code.strip(), cleaned_name)
        
    return course_map

def parse_student_records(text, course_map):
    """
    Parses the student records from the text of a single page.

    Args:
        text (str): The full text content of a PDF page.
        course_map (dict): The dictionary of course mappings for this page.

    Returns:
        list: A list of dictionaries, where each dictionary represents one
              student-subject record.
    """
    # Create an empty list to store the records found on this page
    student_records = []
    
    # Define a regex to find blocks of text that represent a student's record.
    # A student record block reliably starts with a 7-digit seat number at the beginning of a line.
    # - (^\\d{7}.*?)  - Captures a block starting with a 7-digit number at the start of a line. The .*? is non-greedy.
    # - (?=^\\d{7}|\\Z) - This lookahead stops capturing when it sees the *next* 7-digit seat number or the end of the file.
    # - re.MULTILINE | re.DOTALL allows the pattern to work across multiple lines.
    student_block_pattern = re.compile(r'(^\d{7}.*?)(?=^\d{7}|\Z)', re.MULTILINE | re.DOTALL)
    
    # Find all student blocks on the page
    matches = student_block_pattern.finditer(text)

    # Loop through each student block found
    for match in matches:
        # Get the full text of the student block
        block = match.group(0)
        # Split the block into individual lines
        lines = block.strip().split('\n')
        
        try:
            # The first line of the block contains the seat number, name, and marks
            line1 = lines[0]
            
            # Extract data using fixed-width string slicing, based on the PDF's layout
            seat_no = line1[0:7].strip()
            name = line1[8:40].strip().lstrip('/') # Also remove leading slashes often found in names
            
            # Extract the string segments for each course's marks
            theory_marks_str = {
                'I': line1[40:65], 'II': line1[65:90], 'III': line1[90:115], 'IV': line1[115:140]
            }

            # Search for the college name within the student's record block
            college = "Unknown"
            for line in lines:
                if "J.S.M. ALIBAG" in line:
                    college = "J.S.M. ALIBAG"
                    break
            
            # This is a placeholder for practical marks, which were not in the provided text structure
            practical_marks_str = {}

            # Iterate through the courses found on this page to create a record for each
            for roman_num, (course_code, course_name) in course_map.items():
                # Get the mark string for the current course (e.g., for 'I', 'II')
                theory_str = theory_marks_str.get(roman_num, '').strip()
                
                # If there's no mark string for this course, skip it
                if not theory_str: continue

                # Split the mark string (e.g., "30  20 / 50") into parts
                parts = theory_str.split()
                # The external mark is the first part
                theory_external = parts[0] if len(parts) > 0 else 'N/A'
                # The internal mark is the third part
                theory_internal = parts[2] if len(parts) > 2 else 'N/A'
                
                # Create a dictionary for this student-subject record
                record = {
                    'seat_no': seat_no, 'name': name, 'college': college, 
                    'course_code': course_code, 'course_name': course_name,
                    'theory_external': theory_external, 'theory_internal': theory_internal,
                    'practical_marks': 'N/A' # Placeholder for practical marks
                }
                # Add the record to our list
                student_records.append(record)
        except Exception:
            # If any error occurs (e.g., a malformed line), skip this record and continue
            continue
            
    return student_records

def main():
    """
    The main function that orchestrates the entire PDF processing workflow.
    """
    # --- Configuration ---
    # The name of the PDF file to be processed
    pdf_filename = "1S00195 B.Sc. (COMPUTER SCIENCE)(SEM V)(CBCGS)(REVISED) .pdf"
    # The total number of pages in the PDF
    total_pages = 914
    # Create an empty list to hold all student data from all pages
    all_student_data = []
    
    print(f"Starting processing for {total_pages} pages. This will take a while...")

    # Loop through every page of the PDF
    for page_num in range(1, total_pages + 1):
        # Print a progress update every 50 pages
        if page_num % 50 == 0:
            print(f"  ...processing page {page_num}/{total_pages}")

        # Define a temporary filename for the text output of the current page
        text_filename = f"temp_page_{page_num}.txt"
        
        # --- PDF to Text Conversion ---
        # Run the 'pdftotext' command-line tool.
        # -layout: Preserves the original visual layout of the page. This is CRUCIAL.
        # -f: Specifies the first page to process (f for 'first').
        # -l: Specifies the last page to process (l for 'last').
        # We process one page at a time to manage memory and isolate parsing.
        subprocess.run([
            "pdftotext", "-layout", 
            "-f", str(page_num), "-l", str(page_num), 
            pdf_filename, text_filename
        ])
        
        # --- Text Parsing ---
        # Read the content of the generated text file
        with open(text_filename, 'r', encoding='utf-8') as f:
            text = f.read()
        # Delete the temporary text file now that we have its content in memory
        os.remove(text_filename)

        # Find the course information on this page
        course_map = parse_course_lines(text)
        # If no courses are found (e.g., a blank page), skip to the next page
        if not course_map:
            continue
            
        # Find all student records on this page using the course map
        student_data = parse_student_records(text, course_map)
        # Add the records from this page to our main list
        all_student_data.extend(student_data)

    print(f"\nProcessing complete. Found {len(all_student_data)} total records.")
    
    # --- CSV Writing ---
    # Define the name for the final output file
    output_csv = "final_student_data.csv"
    # Define the column headers for the CSV file
    fieldnames = ['seat_no', 'name', 'college', 'course_code', 'course_name', 'theory_external', 'theory_internal', 'practical_marks']
    
    # Open the CSV file in write mode
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        # Create a CSV writer that can write dictionaries
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        # Write the header row
        writer.writeheader()
        # Write all the student data rows
        writer.writerows(all_student_data)
    
    print(f"\nSuccessfully wrote all data to '{output_csv}'.")

# This is a standard Python construct.
# The code inside this 'if' block will only run if the script is executed directly
# (e.g., `python final_parser.py`) and not when it's imported as a module.
if __name__ == '__main__':
    main()
