import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from manage import replace_placeholders_and_insert_table
from PIL import Image, ImageTk
import os
import sys

# ========== Helper for PyInstaller ==========
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # Path used by PyInstaller
    except Exception:
        base_path = os.path.abspath(".")  # Path when running locally
    return os.path.join(base_path, relative_path)

# ========== Dropdown Data ==========
INDIAN_STATES = sorted([
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh",
    "Lakshadweep", "Puducherry"
])

OMC_OPTIONS = [
    "M/s. Indian Oil Corporation Limited",
    "M/s. Bharat Petroleum Corporation Limited",
    "M/s. Reliance Petroleum Corporation Limited",
    "M/s. Reliance BP Mobility Limited",
    "M/s. Hindustan Petroleum Corporation Limited",
    "M/s. Shell Public Limited Company",
    "M/s. Nayara Energy Limited"
]

peso_addresses = {
    "BELAPUR": "A1 & A2 wings,5th Floor,C.G.O. Complex, CBD Belapur,\nNavi Mumbai(M.S.),Mumbai - 400614",
    "VADODARA": "8th Floor, Yash Kamal Building,\nSayajigunj, Vadodara - 390020",
    "BHOPAL": "E-7 /77, IInd floor,Lala Lajpatrai Society,\nNear 12 No. Bus Stop, Arera Colony,\nBhopal(MP) - 462016",
    "WARADHA": "Plot no. 36-37\nWard no. 38, Rathi Layout,\nRashtrabhasha Road, Post Office,\nHind Nagar, Wardha - Maharashtra,\nWaradha - 442003",
    "RAIPUR": "Central Secretariat Building, A-Wing,\nth Floor, Sector-24 Atal Nagar\nNaya raipur, Raipur - 492109",
    "ERNAKULAM": "Kendriya Bhavan, Block C-2,\n3rd Floor, CGO Complex Kakkanad, Ernakulam - 682037",
    "VISAKHAPATNAM": "Door No. 7-20-13,\nKirlampudi Layout,\nVisakhapatnam -530017",
    "SECUNDRABAD": "Room No. 602, 6th Floor,\nC.G.O. Towers, Kavadlguda,\nSecunderabad (Telangana)- 500080",
    "MANGALORE": "2nd floor, City Center,\n Opposite Hotel Roopa,\nBalmatta Road, Mangalore - 575001",
    "VELLORE": "Suthanthira Ponvizha Nagar,\nGandhi Nagar, Vellore,\nTamil Nadu- 632006",
    "CHENNAI": "26, Haddous Rd, Subba Road Avenue,\nNugambakkam, Chennai,\nTamil Nadu - 600006",
    "AGRA": "63/4, A-Wing, IInd floor, Kendralaya\n(CGO Complex), Sanjay Place, Agra-282002",
    "CHANDIGARH": "Shop cum Office 802, Second floor,\nNAC,Manimajra, Chandigarh - 160101",
    "FARIDABAD": "Hall No. 502 & 507, Level 5, Block B,\nOld CGO Complex, NH-4, Faridabad - 121001",
    "KOLKATA": "8, Esplanade East, 1st floor,\nKolkata - 700069",
    "RANCHI": "Sri Mohan, 3rd Floor, Sita Compound,\n5 Main Road, Behind Sushila Automobiles,\nRanchi - 834001",
    "BHUBANESWAR": "Samad House, Plot No-68, Ganga Nagar,\nUnit 6, Bhubaneswar - 751001",
    "PATANA": "4th Floor,'F' Wing,Karpuri Thakur Sadan,\nKendriya Karmchari Parisar(GPOA),\nAshiyana-Digha Road ,Digha, Patna - 800025",
    "ASSAM": "House No. 216, 2nd Floor,\nabove IDBI, Chandmari,\nGuwahati, Assam - 781021",
    "JAIPUR": "Amrapali Circle, Near Power House,\nVaishali Nagar, Jaipur - 302021",
    "DEHARADUN": "42/1,Indira Nagar, Near Asian School,\nDehradun - 248006",
    "ALLAHABAD": "Kendraiya Sadan (GPOA), 3rd & 4th Floor,\n34-A, Mahatma Gandhi Marg,\nCivil Lines, Allahabad – 211001"
}

PLACEHOLDER_MAP = {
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
    "Police Station": "police_station"
}

MANDATORY_FIELDS = ["Company Name"]
FIELDS = list(PLACEHOLDER_MAP.keys())
vehicle_entries = []

# ========== Validation ==========
def validate_numeric_input(action, value_if_allowed):
    if action != '1':  # not insertion
        return True
    return value_if_allowed.isdigit()

def add_vehicle_row():
    row = tk.Frame(vehicle_container, bg="#f9f9f9")
    row.pack(pady=4, fill="x")
    name_entry = ttk.Entry(row, width=25)
    cap_entry = ttk.Entry(row, width=20, validate="key", validatecommand=vcmd)
    rc_entry = ttk.Entry(row, width=25)
    ttk.Label(row, text="Name:").pack(side=tk.LEFT, padx=5)
    name_entry.pack(side=tk.LEFT, padx=5)
    ttk.Label(row, text="Capacity:").pack(side=tk.LEFT)
    cap_entry.pack(side=tk.LEFT, padx=5)
    ttk.Label(row, text="RC Number:").pack(side=tk.LEFT)
    rc_entry.pack(side=tk.LEFT, padx=5)
    vehicle_entries.append((name_entry, cap_entry, rc_entry))

def generate():
    replacements = {}
    for label, widget in input_fields.items():
        key = PLACEHOLDER_MAP.get(label)
        if not key:
            continue
        if label == "Address of respective Circle office":
            selected = widget.get()
            replacements[key] = peso_addresses.get(selected, "")
        else:
            replacements[key] = widget.get()

    company_name = replacements.get("company_name", "").strip()
    if not company_name:
        messagebox.showerror("Missing Info", "❌ 'Company Name' is required.")
        return

    pincode = replacements.get("pincode", "").strip()
    if not (pincode.isdigit() and len(pincode) == 6):
        messagebox.showerror("Invalid Input", "❌ Pin Code must be exactly 6 digits.")
        return

    vehicles = [
        (v[0].get(), v[1].get(), v[2].get())
        for v in vehicle_entries
        if v[0].get() and v[1].get().isdigit() and v[2].get()
    ]

    try:
        output_file = f"{company_name.replace(' ', '_')}.docx"
        template_path = resource_path("template.docx")
        replace_placeholders_and_insert_table(template_path, output_file, replacements, vehicles)
        messagebox.showinfo("Success", f"✅ Document saved as:\n{output_file}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ========== GUI Layout ==========
root = tk.Tk()
root.title("RPS PESO Document Generator")
root.geometry("950x780")
root.configure(bg="#f0f4f8")

style = ttk.Style()
style.configure("TLabel", font=("Segoe UI", 10), background="#f0f4f8")
style.configure("TButton", font=("Segoe UI", 10, "bold"))
style.configure("TEntry", font=("Segoe UI", 10))

vcmd = (root.register(validate_numeric_input), '%d', '%P')

header_frame = tk.Frame(root, bg="#f0f4f8")
header_frame.pack(fill="x", padx=20, pady=(10, 5))

# Compressed Logo (Right-aligned)
try:
    logo_image = Image.open(resource_path("Repos_logo.png"))
    logo_image = logo_image.resize((60, 40), Image.LANCZOS)
    logo_photo = ImageTk.PhotoImage(logo_image)
    logo_label = tk.Label(header_frame, image=logo_photo, bg="#f0f4f8")
    logo_label.image = logo_photo
    logo_label.pack(side=tk.RIGHT, padx=5)
except Exception as e:
    print(f"⚠️ Logo load failed: {e}")

# Title (Left)
title_label = tk.Label(header_frame, text="RPS PESO Document", font=("Segoe UI", 18, "bold"), bg="#f0f4f8", fg="#003366")
title_label.pack(side=tk.LEFT, padx=20)

main_frame = ttk.Frame(root)
main_frame.pack(padx=20, pady=10, fill="both", expand=True)

form_frame = ttk.LabelFrame(main_frame, text="Form Details")
form_frame.pack(side=tk.TOP, fill="x", padx=10, pady=10)

input_fields = {}
for idx, label in enumerate(FIELDS):
    display_label = f"{label} *" if label in MANDATORY_FIELDS else label
    ttk.Label(form_frame, text=display_label).grid(row=idx // 2, column=(idx % 2) * 2, sticky="e", padx=10, pady=6)

    if label == "State":
        var = tk.StringVar()
        dropdown = ttk.Combobox(form_frame, textvariable=var, values=INDIAN_STATES, state="readonly", width=40)
        dropdown.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = var
    elif label == "OMC":
        var = tk.StringVar()
        dropdown = ttk.Combobox(form_frame, textvariable=var, values=OMC_OPTIONS, state="readonly", width=40)
        dropdown.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = var
    elif label == "Address of respective Circle office":
        var = tk.StringVar()
        dropdown = ttk.Combobox(form_frame, textvariable=var, values=list(peso_addresses.keys()), state="readonly", width=40)
        dropdown.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = var
    elif label == "Date":
        date_entry = DateEntry(form_frame, width=42, date_pattern="dd-mm-yyyy")
        date_entry.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = date_entry
    elif label in ["Pin Code", "HSD Consumption (KL /Month)"]:
        entry = ttk.Entry(form_frame, width=45, validate="key", validatecommand=vcmd)
        entry.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = entry
    else:
        entry = ttk.Entry(form_frame, width=45)
        entry.grid(row=idx // 2, column=(idx % 2) * 2 + 1, padx=10, pady=6)
        input_fields[label] = entry

vehicle_frame = ttk.LabelFrame(main_frame, text="Vehicle Details")
vehicle_frame.pack(fill="x", padx=10, pady=10)

vehicle_container = tk.Frame(vehicle_frame, bg="#f9f9f9")
vehicle_container.pack(padx=10, pady=5, fill="x")

add_vehicle_row()
ttk.Button(vehicle_frame, text="➕ Add Another Vehicle", command=add_vehicle_row).pack(pady=8)
ttk.Button(root, text="🚀 Generate Document", command=generate).pack(pady=20)

root.mainloop()
