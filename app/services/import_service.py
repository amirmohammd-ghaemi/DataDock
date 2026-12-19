import os
import csv

def analyze_csv(file_path):
    profile={
        "total_rows": 0,
        "total_columns":0,
        "columns":[],
        "empty_cells":0,
        "duplicate_rows":0,
        "column_profiles":{}
    }
    with open(file_path, encoding="utf-8-sig", newline="") as file:
        reader=csv.DictReader(file)
        profile["columns"]=reader.fieldnames
        profile["total_columns"]=len(reader.fieldnames)
        for column in reader.fieldnames:
            profile["column_profiles"][column]={
                "total_values":0,
                "missing_values":0,
                "unique_values":0,
                "detected_type":"unknown",
                "type_distribution" : {},
                "statistics" : {}
            }
        column_values={
            column:set()
            for column in profile["columns"]
        }
        seen_rows=set()
        for row in reader:
            if all(value is None or value.strip()=="" for value in row.values()):
                continue
            profile["total_rows"]+=1
            row_values=tuple(row.values())
            if row_values in seen_rows:
                profile["duplicate_rows"]+=1
            else:
                seen_rows.add(row_values)


            storage_path=save_csv(
                file=file,
                upload_folder=current_app.config["UPLOAD_FOLDER"],
                user_id=current_user.id
            )



            for column, value in row.items():
                column_values[column].add(value)
                profile["column_profiles"][column]["total_values"]+=1

            for column, values in column_values.items():
                profile["column_profiles"][column]["unique_values"]=len(values)


            
            for value in row.values():
                if value.strip()=="":
                    profile["empty_cells"]+=1
            

    return profile