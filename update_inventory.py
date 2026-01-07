
import pandas as pd
import datetime
import random

raw_data = """
Paracetamol 500 mg – 10 tablets
Ibuprofen 400 mg – 15 tablets
Aspirin 75 mg – 30 tablets
Amoxicillin 250 mg – 15 capsules
Azithromycin 500 mg – 3 tablets
Ciprofloxacin 500 mg – 10 tablets
Doxycycline 100 mg – 14 capsules
Metronidazole 400 mg – 20 tablets
Cefixime 200 mg – 10 tablets
Ceftriaxone 1 g – 5 injections
Pantoprazole 40 mg – 7 tablets
Omeprazole 20 mg – 14 capsules
Ranitidine 150 mg – 20 tablets
Famotidine 20 mg – 10 tablets
Domperidone 10 mg – 15 tablets
Ondansetron 4 mg – 10 tablets
Cetirizine 10 mg – 10 tablets
Loratadine 10 mg – 7 tablets
Levocetirizine 5 mg – 10 tablets
Montelukast 10 mg – 10 tablets
Vitamin C 500 mg – 20 tablets
Vitamin D3 60000 IU – 4 capsules
Calcium carbonate 500 mg – 30 tablets
Iron tablets – 30 tablets
Folic acid 5 mg – 20 tablets
Multivitamin capsules – 30 capsules
Zinc tablets – 20 tablets
ORS sachets – 10 sachets
Paracetamol syrup – 60 ml
Cough syrup – 100 ml
Ambroxol syrup – 100 ml
Salbutamol syrup – 60 ml
Antacid syrup – 170 ml
Lactulose syrup – 200 ml
Insulin injection – 1 vial
Metformin 500 mg – 30 tablets
Glimepiride 2 mg – 30 tablets
Amlodipine 5 mg – 30 tablets
Losartan 50 mg – 30 tablets
Atenolol 50 mg – 30 tablets
Hydrochlorothiazide 25 mg – 20 tablets
Furosemide 40 mg – 15 tablets
Atorvastatin 10 mg – 30 tablets
Rosuvastatin 10 mg – 30 tablets
Clopidogrel 75 mg – 30 tablets
Warfarin 5 mg – 10 tablets
Heparin injection – 5 vials
Diclofenac 50 mg – 10 tablets
Aceclofenac 100 mg – 10 tablets
Naproxen 250 mg – 10 tablets
Tramadol 50 mg – 10 capsules
Morphine injection – 2 ampoules
Diazepam 5 mg – 10 tablets
Alprazolam 0.5 mg – 10 tablets
Clonazepam 0.5 mg – 10 tablets
Sertraline 50 mg – 30 tablets
Fluoxetine 20 mg – 30 capsules
Amitriptyline 10 mg – 20 tablets
Risperidone 2 mg – 20 tablets
Olanzapine 5 mg – 20 tablets
Haloperidol 5 mg – 10 tablets
Levetiracetam 500 mg – 20 tablets
Phenytoin 100 mg – 30 capsules
Valproate 200 mg – 20 tablets
Carbamazepine 200 mg – 20 tablets
Paracetamol injection – 5 vials
Normal saline – 500 ml
Ringer lactate – 500 ml
Dextrose 5% – 500 ml
Insulin syringe – 10 units
Syringe 5 ml – 20 pieces
Surgical gloves – 50 pairs
Face masks – 100 pieces
Hand sanitizer – 500 ml
Betadine solution – 100 ml
Chlorhexidine solution – 100 ml
Hydrogen peroxide – 100 ml
Neomycin ointment – 15 g
Mupirocin ointment – 10 g
Clotrimazole cream – 20 g
Ketoconazole shampoo – 100 ml
Fluconazole 150 mg – 2 tablets
Acyclovir 400 mg – 10 tablets
Oseltamivir 75 mg – 10 capsules
Ivermectin 12 mg – 2 tablets
Albendazole 400 mg – 1 tablet
Meclizine 25 mg – 10 tablets
Dimercaprol injection – 2 vials
Activated charcoal – 10 sachets
Oral rehydration salts – 20 sachets
Eye drops (antibiotic) – 10 ml
Artificial tears – 10 ml
Ear drops – 10 ml
Nasal spray – 15 ml
Saline nasal drops – 10 ml
Prednisolone 5 mg – 10 tablets
Hydrocortisone injection – 5 vials
Dexamethasone injection – 5 vials
Betamethasone ointment – 15 g
Antifungal powder – 50 g
"""

# Manual mapping for category and indications to ensure RAG works
info_map = {
    "Paracetamol": ("Analgesic/Antipyretic", "Fever, Headache, Pain"),
    "Ibuprofen": ("NSAID", "Pain, Fever, Inflammation, Arthritis"),
    "Aspirin": ("NSAID/Antiplatelet", "Pain, Heart Protection, Blood Thinner"),
    "Amoxicillin": ("Antibiotic", "Bacterial Infections"),
    "Azithromycin": ("Antibiotic", "Throat Infection, Bacterial Infections"),
    "Ciprofloxacin": ("Antibiotic", "UTI, Bacterial Infections"),
    "Doxycycline": ("Antibiotic", "Acne, Bacterial Infections"),
    "Metronidazole": ("Antibiotic", "Dental Infections, Stomach Infection"),
    "Cefixime": ("Antibiotic", "Typhoid, Respiratory Infections"),
    "Ceftriaxone": ("Antibiotic", "Severe Infections, Meningitis"),
    "Pantoprazole": ("PPI", "Acidity, Gastritis, GERD"),
    "Omeprazole": ("PPI", "Acidity, Ulcers"),
    "Ranitidine": ("H2 Blocker", "Acidity, Heartburn"),
    "Famotidine": ("H2 Blocker", "Acidity"),
    "Domperidone": ("Antiemetic", "Nausea, Vomiting"),
    "Ondansetron": ("Antiemetic", "Nausea, Vomiting (Chemo induced)"),
    "Cetirizine": ("Antihistamine", "Allergy, Runny Nose, Itching"),
    "Loratadine": ("Antihistamine", "Allergy"),
    "Levocetirizine": ("Antihistamine", "Severe Allergy"),
    "Montelukast": ("Leukotriene Antagonist", "Asthma, Allergy"),
    "Vitamin C": ("Supplement", "Immunity, Scurvy"),
    "Vitamin D3": ("Supplement", "Bone Health, Vitamin D Deficiency"),
    "Calcium carbonate": ("Supplement", "Bone Strength"),
    "Iron tablets": ("Supplement", "Anemia, Iron Deficiency"),
    "Folic acid": ("Supplement", "Anemia, Pregnancy Support"),
    "Multivitamin": ("Supplement", "General Health, Weakness"),
    "Zinc": ("Supplement", "Immunity, Diarrhea"),
    "ORS": ("Electrolyte", "Dehydration"),
    "Cough": ("Cough Syrup", "Cough"),
    "Ambroxol": ("Expectorant", "Wet Cough, Phlegm"),
    "Salbutamol": ("Bronchodilator", "Asthma, Breathing Difficulty"),
    "Antacid": ("Antacid", "Heartburn, Acidity"),
    "Lactulose": ("Laxative", "Constipation"),
    "Insulin": ("Antidiabetic", "Diabetes Type 1/2"),
    "Metformin": ("Antidiabetic", "Diabetes Type 2, PCOS"),
    "Glimepiride": ("Antidiabetic", "Diabetes Type 2"),
    "Amlodipine": ("Antihypertensive", "High Blood Pressure"),
    "Losartan": ("Antihypertensive", "High Blood Pressure"),
    "Atenolol": ("Antihypertensive", "High Blood Pressure, Angina"),
    "Hydrochlorothiazide": ("Diuretic", "Hypertension, Edema"),
    "Furosemide": ("Diuretic", "Edema, Fluid Retention"),
    "Atorvastatin": ("Statin", "Cholesterol, Heart Health"),
    "Rosuvastatin": ("Statin", "Cholesterol"),
    "Clopidogrel": ("Antiplatelet", "Prevent Heart Attack/Stroke"),
    "Warfarin": ("Anticoagulant", "Blood Clot Prevention"),
    "Heparin": ("Anticoagulant", "Hospital Blood Conservation"),
    "Diclofenac": ("NSAID", "Severe Pain, Joint Pain"),
    "Aceclofenac": ("NSAID", "Arthritis, Pain"),
    "Naproxen": ("NSAID", "Migraine, Joint Pain"),
    "Tramadol": ("Opioid Analgesic", "Severe Pain"),
    "Morphine": ("Opioid Analgesic", "Extreme Pain"),
    "Diazepam": ("Benzodiazepine", "Anxiety, Seizures"),
    "Alprazolam": ("Benzodiazepine", "Anxiety, Panic"),
    "Clonazepam": ("Benzodiazepine", "Epilepsy, Anxiety"),
    "Sertraline": ("SSRI", "Depression, Anxiety"),
    "Fluoxetine": ("SSRI", "Depression, OCD"),
    "Amitriptyline": ("TCA", "Neuropathic Pain, Depression, Migraine"),
    "Risperidone": ("Antipsychotic", "Schizophrenia"),
    "Olanzapine": ("Antipsychotic", "Bipolar, Schizophrenia"),
    "Haloperidol": ("Antipsychotic", "Psychosis"),
    "Levetiracetam": ("Antiepileptic", "Epilepsy"),
    "Phenytoin": ("Antiepileptic", "Seizures"),
    "Valproate": ("Antiepileptic", "Epilepsy, Bipolar"),
    "Carbamazepine": ("Antiepileptic", "Nerve Pain, Seizures"),
    "Normal saline": ("IV Fluid", "Dehydration"),
    "Ringer lactate": ("IV Fluid", "Trauma, Dehydration"),
    "Dextrose": ("IV Fluid", "Low Sugar, Energy"),
    "Syringe": ("Consumable", "Injection"),
    "Gloves": ("Consumable", "Safety"),
    "Masks": ("Consumable", "Safety"),
    "Sanitizer": ("Disinfectant", "Hygiene"),
    "Betadine": ("Antiseptic", "Wound Cleaning"),
    "Chlorhexidine": ("Antiseptic", "Cleaning"),
    "Hydrogen peroxide": ("Antiseptic", "Wound Cleaning"),
    "Neomycin": ("Antibiotic Ointment", "Skin Infection"),
    "Mupirocin": ("Antibiotic Ointment", "Skin Infection"),
    "Clotrimazole": ("Antifungal", "Ringworm, Fungal Infection"),
    "Ketoconazole": ("Antifungal", "Dandruff"),
    "Fluconazole": ("Antifungal", "Yeast Infection"),
    "Acyclovir": ("Antiviral", "Herpes, Chickenpox"),
    "Oseltamivir": ("Antiviral", "Flu, Influenza"),
    "Ivermectin": ("Antiparasitic", "Worms, Scabies"),
    "Albendazole": ("Antiparasitic", "Worms"),
    "Meclizine": ("Antihistamine", "Motion Sickness, Vertigo"),
    "Dimercaprol": ("Antidote", "Heavy Metal Poisoning"),
    "Activated charcoal": ("Antidote", "Poisoning"),
    "Oral rehydration salts": ("Electrolyte", "Dehydration"),
    "Eye drops": ("Eye Care", "Eye Infection"),
    "Artificial tears": ("Eye Care", "Dry Eyes"),
    "Ear drops": ("Ear Care", "Ear Pain/Wax"),
    "Nasal spray": ("Nasal Decongestant", "Blocked Nose"),
    "Prednisolone": ("Steroid", "Allergy, Inflammation"),
    "Hydrocortisone": ("Steroid", "Allergy, Shock"),
    "Dexamethasone": ("Steroid", "Inflammation"),
    "Betamethasone": ("Steroid", "Eczema"),
    "Antifungal": ("Antifungal", "Fungal Infection"),
}

records = []
lines = raw_data.strip().split('\n')
for i, line in enumerate(lines):
    if not line.strip(): continue
    
    parts = line.split('–')
    name_dose = parts[0].strip()
    qty_form = parts[1].strip() if len(parts) > 1 else "Unknown"
    
    # Extract Stock Number
    stock = ''.join(filter(str.isdigit, qty_form.split()[0]))
    if not stock: stock = "0"
    
    med_id = f"M{i+100:03d}"
    
    # Match Category/Indications
    cat = "General"
    ind = "Consult Pharmacist"
    
    for key, (c, i_text) in info_map.items():
        if key.lower() in name_dose.lower():
            cat = c
            ind = i_text
            break
            
    # Mock Expiry and Location
    expiry = "2026-12-31"
    shelf = f"Shelf {random.choice(['A','B','C'])}{random.randint(1,5)}"
    
    records.append({
        "MedicineID": med_id,
        "Name": name_dose,
        "Category": cat,
        "StockLevel": stock,
        "ExpiryDate": expiry,
        "Location": shelf,
        "Indications": ind
    })

df = pd.DataFrame(records)
df.to_csv("inventory.csv", index=False)
print("Inventory updated successfully!")
