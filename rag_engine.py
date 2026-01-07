
import pandas as pd
import os

class PharmacyRAG:
    def __init__(self, data_path="inventory.csv"):
        self.data_path = data_path
        self.df = None
        self.load_data()

    def load_data(self):
        """Loads the inventory CSV data."""
        try:
            if os.path.exists(self.data_path):
                self.df = pd.read_csv(self.data_path)
                print(f"Data loaded successfully from {self.data_path}")
            else:
                print(f"Error: {self.data_path} not found.")
                # Create empty DF structure if file missing to avoid crashes
                self.df = pd.DataFrame(columns=["MedicineID","Name","Category","StockLevel","ExpiryDate","Location","Indications"])
        except Exception as e:
            print(f"Error loading data: {e}")
            self.df = pd.DataFrame(columns=["MedicineID","Name","Category","StockLevel","ExpiryDate","Location","Indications"])

    def check_stock(self, query):
        """
        Scans the user query checking if any medicine name in the inventory 
        is mentioned. Returns stock info for matches.
        """
        if self.df is None or self.df.empty:
            return "Inventory data is not available."

        query = query.lower()
        found_medicines = []
        
        # Forward Scan: Check if any DB medicine is in the User Query
        for index, row in self.df.iterrows():
            med_name = str(row['Name']).lower()
            # Simple check: is 'paracetamol' in 'do you have paracetamol?'
            # We split name to handle 'Paracetamol 500mg' -> checking just 'paracetamol' might be safer
            # For now, let's check if the base name components are present
            if med_name in query or any(part in query for part in med_name.split() if len(part) > 3):
                found_medicines.append(row)

        if not found_medicines:
            return "" # Return empty if no specific medicine asked for, to avoid noise
        
        info_list = []
        # Deduplicate by ID to avoid printing same med twice if logic matches multiple parts
        seen_ids = set()
        for row in found_medicines:
            if row['MedicineID'] in seen_ids:
                continue
            seen_ids.add(row['MedicineID'])
            
            info = (
                f"- **Name**: {row['Name']}\n"
                f"  - Stock: {row['StockLevel']}\n"
                f"  - Location: {row['Location']}\n"
                f"  - Expiry: {row['ExpiryDate']}\n"
            )
            info_list.append(info)
        
        return "\n".join(info_list)

    def find_medicine_by_ailment(self, query):
        """
        Scans the user query for keywords that might match known indications.
        """
        if self.df is None or self.df.empty:
            return "Inventory data is not available."

        query = query.lower()
        found_medicines = []

        # Iterate over all rows and check if their indications appear in the query
        for index, row in self.df.iterrows():
            indications = str(row['Indications']).lower().split(',')
            # Clean up indications
            indications = [i.strip() for i in indications]
            
            for ailment in indications:
                if ailment in query:
                    found_medicines.append((row, ailment))
                    break # Found a match for this medicine
        
        if not found_medicines:
            return ""
        
        info_list = []
        seen_ids = set()
        for row, ailment_match in found_medicines:
            if row['MedicineID'] in seen_ids:
                continue
            seen_ids.add(row['MedicineID'])
            
            info = (
                f"- **{row['Name']}** (Category: {row['Category']})\n"
                f"  - Matches ailment: '{ailment_match}'\n"
                f"  - Indications: {row['Indications']}\n"
                f"  - Stock Available: {row['StockLevel']}\n"
                f"  - Location: {row['Location']}"
            )
            info_list.append(info)
        
        return "\n".join(info_list)

    def get_full_inventory_summary(self):
        """Returns a brief summary of all items."""
        if self.df is None or self.df.empty:
            return "Inventory is empty."
        
        return self.df[['Name', 'StockLevel', 'Category']].to_markdown(index=False)
