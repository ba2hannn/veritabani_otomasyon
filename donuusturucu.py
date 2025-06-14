import os
import shutil

def process_files():
    # Get the current directory
    current_directory = os.path.dirname(os.path.abspath(__file__))
    
    # Create a new folder for all files
    collection_folder = os.path.join(current_directory, "collected_files")
    if not os.path.exists(collection_folder):
        os.makedirs(collection_folder)
    
    # Loop through all files in the directory
    for filename in os.listdir(current_directory):
        file_path = os.path.join(current_directory, filename)
        
        # Skip the collection folder itself and non-files
        if file_path == collection_folder or not os.path.isfile(file_path):
            continue
            
        # Process SQL files
        if filename.endswith('.sql'):
            # Create the new filename with .py extension
            new_filename = os.path.splitext(filename)[0] + '.py'
            new_path = os.path.join(collection_folder, new_filename)
            
            # Copy file to the collection folder with new name
            shutil.copy2(file_path, new_path)
            print(f"Converted and copied: {filename} -> {new_filename}")
            
        # Copy all .py files
        elif filename.endswith('.py'):
            new_path = os.path.join(collection_folder, filename)
            shutil.copy2(file_path, new_path)
            print(f"Copied: {filename}")

if __name__ == "__main__":
    process_files()
    print("All SQL and PY files have been collected.")
