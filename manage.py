from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FIELD_MAP = {
    "Company Name": "company_name",
    "Date": "date",
    "Address of respective Circle office": "address_circle_office",
    "Authorized Person Name": "authorized_person_name",
    "Authorized Person Designation": "authorized_person_designation",
    "Site Address": "site_address",
    "Business Address": "business_address",
    "Tank Size": "tanksize",
    "Business Type": "business_type",
    "HSD Consumption (KL /Month)": "hsd_consumption",
    "Supply from Depot": "supply_from_depot",
    "OMC": "omc",
    "OMC Address": "omc_address",
    "Police Station": "police_station",
}

def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_el = OxmlElement(f'w:{edge}')
        edge_el.set(qn('w:val'), 'single')
        edge_el.set(qn('w:sz'), '6')
        edge_el.set(qn('w:space'), '0')
        edge_el.set(qn('w:color'), '000000')
        borders.append(edge_el)
    tcPr.append(borders)

def replace_placeholders_and_insert_table(doc_path, output_path, replacements, vehicles):
    doc = Document(doc_path)
    table_inserted = False
    paragraphs = doc.paragraphs

    print("DEBUG - Vehicles received in manage.py:", vehicles)
    for v in vehicles:
        print("Length of tuple:", len(v), "Value:", v)

    for para in paragraphs:
        if "{{vehicle_table}}" in para.text:
            p = para._element
            parent = p.getparent()
            index = parent.index(p)
            parent.remove(p)

            table = doc.add_table(rows=1, cols=5)
            try:
                table.style = "Table Grid"
            except KeyError:
                print("⚠️ 'Table Grid' style not found, using manual borders.")

            hdr_cells = table.rows[0].cells
            headers = ["Sr. No.", "Vehicle Number", "Make", "Model", "Tank Capacity (LTR)"]
            for cell, header in zip(hdr_cells, headers):
                cell.text = header
                set_cell_border(cell)

            for idx, vehicle in enumerate(vehicles, start=1):
                if len(vehicle) != 4:
                    print(f"Skipping vehicle row {idx}: wrong number of fields ({len(vehicle)})")
                    continue
                rc_number, make, model, capacity = vehicle
                row_cells = table.add_row().cells
                row_cells[0].text = str(idx)
                row_cells[1].text = rc_number
                row_cells[2].text = make
                row_cells[3].text = model
                row_cells[4].text = capacity
                for cell in row_cells:
                    set_cell_border(cell)

            parent.insert(index, table._element)
            table_inserted = True
            continue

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

# --- CLI MODE for manual testing ---
def collect_user_inputs():
    data = {}
    print("Enter general information:\n")
    for label in FIELD_MAP:
        data[FIELD_MAP[label]] = input(f"{label}: ").strip()
    return data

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
        rc_number = input("  Vehicle Number: ").strip()
        make = input("  Make: ").strip()
        model = input("  Model: ").strip()
        capacity = input("  Tank Capacity (LTR): ").strip()
        vehicles.append((rc_number, make, model, capacity))
    return vehicles

def main():
    data = collect_user_inputs()
    company_name = data.get("company_name", "").strip()
    if not company_name:
        print("❌ Error: 'Company Name' is mandatory. Please enter a valid name.")
        return
    vehicles = collect_vehicles()
    input_file = "template.docx"
    output_file = f"{company_name.replace(' ', '_')}.docx"
    replace_placeholders_and_insert_table(input_file, output_file, data, vehicles)

if __name__ == "__main__":
    main()
