from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Step 1: Field-to-placeholder mapping
FIELD_MAP = {
    "Company Name": "company_name",
    "Date": "date",
    "Address of respective Circle office": "address_circle_office",
    "Authorized Person Name": "authorized_person_name",
    "Authorized Person Designation": "authorized_person_designation",
    "Site Address": "site_address",
    "Business Address": "business_address",
    "Survey No./Khata No./Plot No.": "survey",
    "Tahsil": "tahsil",
    "District": "district",
    "State": "state",
    "Pin Code": "pincode",
    "Business Type": "business_type",
    "HSD Consumption (KL /Month)": "hsd_consumption",
    "Supply from Depot": "supply_from_depot",
    "OMC": "omc",
    "OMC Address": "omc_address",
    "Police Station": "police_station",
}

# Step 2: Collect user inputs
def collect_user_inputs():
    data = {}
    print("Enter general information:\n")
    for label in FIELD_MAP:
        data[FIELD_MAP[label]] = input(f"{label}: ").strip()
    return data

# Step 3: Ask how many vehicles and collect that many entries
def collect_vehicles():
    while True:
        try:
            count = int(input("\n🔹 How many vehicles do you want to enter? "))
            break
        except ValueError:
            print("Please enter a valid number.")
    
    vehicles = []
    for i in range(1, count + 1):
        print(f"\nVehicle {i}:")
        name = input("  Name of Vehicle: ").strip()
        capacity = input("  Tank Capacity (LTR): ").strip()
        rc_number = input("  RC Number: ").strip()
        vehicles.append((name, capacity, rc_number))
    return vehicles

# Step 4: Utility to add borders
def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_el = OxmlElement(f'w:{edge}')
        edge_el.set(qn('w:val'), 'single')
        edge_el.set(qn('w:sz'), '6')  # Border thickness
        edge_el.set(qn('w:space'), '0')
        edge_el.set(qn('w:color'), '000000')
        borders.append(edge_el)
    tcPr.append(borders)

# Step 5: Replace placeholders and insert vehicle table
def replace_placeholders_and_insert_table(doc_path, output_path, replacements, vehicles):
    doc = Document(doc_path)
    table_inserted = False
    paragraphs = doc.paragraphs

    for i, para in enumerate(paragraphs):
        if "{{vehicle_table}}" in para.text:
            p = para._element
            parent = p.getparent()
            index = parent.index(p)
            parent.remove(p)

            # Create the table with 4 columns
            table = doc.add_table(rows=1, cols=4)
            try:
                table.style = "Table Grid"
            except KeyError:
                print("⚠️ 'Table Grid' style not found, using manual borders.")

            # Header row
            hdr_cells = table.rows[0].cells
            headers = ["Sr. No.", "Name of Vehicles", "Tank Capacity (LTR)", "RC Number"]
            for cell, header in zip(hdr_cells, headers):
                cell.text = header
                set_cell_border(cell)

            # Data rows
            for idx, (name, cap, rc) in enumerate(vehicles, start=1):
                row_cells = table.add_row().cells
                row_cells[0].text = str(idx)
                row_cells[1].text = name
                row_cells[2].text = cap
                row_cells[3].text = rc
                for cell in row_cells:
                    set_cell_border(cell)

            parent.insert(index, table._element)
            table_inserted = True
            continue

        # Replace text placeholders
        full_text = ''.join(run.text for run in para.runs)
        new_text = full_text
        for key, val in replacements.items():
            new_text = new_text.replace(f"{{{{{key}}}}}", val)

        if new_text != full_text:
            para.clear()
            para.add_run(new_text)

    doc.save(output_path)
    print(f"\n✅ Document saved to: {output_path}")
    if not table_inserted:
        print("⚠️ {{vehicle_table}} placeholder not found. Table not inserted.")

# Step 6: Main entry point
def main():
    data = collect_user_inputs()
    
    # Enforce mandatory company name
    company_name = data.get("company_name", "").strip()
    if not company_name:
        print("❌ Error: 'Company Name' is mandatory. Please enter a valid name.")
        return  # Exit the program

    vehicles = collect_vehicles()
    input_file = "template.docx"
    output_file = f"{company_name.replace(' ', '_')}.docx"

    replace_placeholders_and_insert_table(input_file, output_file, data, vehicles)


if __name__ == "__main__":
    main()
