import os
import shutil
import json


# --------------------------------
# LOAD JSON CONFIGURATION
# --------------------------------

with open("config.json", "r") as file:
    categories = json.load(file)

with open("history.json", "r") as file:
    history = json.load(file)

# --------------------------------
# FOLDER VALIDATION
# --------------------------------

while True:

    folder_path = input("Enter folder path: ")

    if os.path.isdir(folder_path):
        break

    print("❌ Folder not found. Please enter a valid folder path.")


# --------------------------------
# MAIN MENU
# --------------------------------

while True:

    print("\n================================")
    print("     SMART FILE ORGANIZER")
    print("================================")
    print("1. Organize files")
    print("2. Search files")
    print("3. Sort files")
    print("4. Undo last organization")
    print("5. Exit")

    choice = input("\nEnter your choice: ")


    # --------------------------------
    # ORGANIZE FILES
    # --------------------------------

    if choice == "1":

        files = os.listdir(folder_path)

        organized_files = []

        for file in files:

            # Ignore folders
            if not os.path.isfile(
                os.path.join(folder_path, file)
            ):
                continue


            # Get file extension
            extension = os.path.splitext(file)[1].lower()


            # Find category from JSON
            category = "Others"

            for category_name, extensions in categories.items():

                if extension in extensions:

                    category = category_name
                    break


            # Create category folder
            category_path = os.path.join(
                folder_path,
                category
            )

            if not os.path.exists(category_path):

                os.mkdir(category_path)


            # Source and destination
            source = os.path.join(
                folder_path,
                file
            )

            destination = os.path.join(
                category_path,
                file
            )


            # --------------------------------
            # HANDLE DUPLICATE FILES
            # --------------------------------

            if os.path.exists(destination):

                name, extension = os.path.splitext(file)

                count = 1

                while os.path.exists(destination):

                    new_name = (
                        name
                        + "_"
                        + str(count)
                        + extension
                    )

                    destination = os.path.join(
                        category_path,
                        new_name
                    )

                    count += 1


            # --------------------------------
            # MOVE FILE
            # --------------------------------

            try:

                shutil.move(
                    source,
                    destination
                )

                organized_files.append(
                    (file, category)
                )

                history.append(
                    [source, destination]
                )

                with open("history.json", "w") as file:
                    json.dump(history, file, indent=4)
            except Exception as e:

                print(
                    "❌ Could not move:",
                    file
                )

                print(
                    "Reason:",
                    e
                )


        # --------------------------------
        # ORGANIZATION RESULT
        # --------------------------------

        print("\nOrganized successfully!\n")

        if len(organized_files) == 0:

            print("No files to organize.")

        else:

            for file, category in organized_files:

                print(
                    file,
                    "→",
                    category
                )


    # --------------------------------
    # SEARCH FILES
    # --------------------------------

    elif choice == "2":

        search = input(
            "\nEnter file name to search: "
        ).strip().lower()

        found = False


        for root, folders, files in os.walk(
            folder_path
        ):

            for file in files:

                if search in file.lower():

                    full_path = os.path.join(
                        root,
                        file
                    )

                    extension = os.path.splitext(
                        file
                    )[1]

                    size = os.path.getsize(
                        full_path
                    )


                    print(
                        "\n========== FILE FOUND =========="
                    )

                    print(
                        "Name     :",
                        file
                    )

                    print(
                        "Type     :",
                        extension
                    )

                    print(
                        "Size     :",
                        size,
                        "bytes"
                    )

                    print(
                        "Location :",
                        full_path
                    )

                    found = True


        if not found:

            print("\nFile not found.")


    # --------------------------------
    # SORT FILES
    # --------------------------------

    elif choice == "3":

        print(
            "\n========== SORT FILES =========="
        )

        print("1. Sort by name")
        print("2. Sort by size")
        print("3. Sort by date")

        sort_choice = input(
            "\nEnter your choice: "
        )


        file_list = []


        # Search files inside folder
        # and subfolders

        for root, folders, files in os.walk(
            folder_path
        ):

            for file in files:

                full_path = os.path.join(
                    root,
                    file
                )

                file_list.append(
                    full_path
                )


        if len(file_list) == 0:

            print("\nNo files found.")


        # --------------------------------
        # SORT BY NAME
        # --------------------------------

        elif sort_choice == "1":

            file_list.sort(
                key=lambda path:
                os.path.basename(path).lower()
            )

            print(
                "\nFiles sorted by name:\n"
            )

            for path in file_list:

                print(
                    os.path.basename(path)
                )


        # --------------------------------
        # SORT BY SIZE
        # --------------------------------

        elif sort_choice == "2":

            file_list.sort(
                key=os.path.getsize
            )

            print(
                "\nFiles sorted by size:\n"
            )

            for path in file_list:

                size = os.path.getsize(
                    path
                )

                print(
                    os.path.basename(path),
                    "→",
                    size,
                    "bytes"
                )


        # --------------------------------
        # SORT BY DATE
        # --------------------------------

        elif sort_choice == "3":

            file_list.sort(
                key=os.path.getmtime
            )

            print(
                "\nFiles sorted by date:\n"
            )

            for path in file_list:

                date = os.path.getmtime(
                    path
                )

                print(
                    os.path.basename(path),
                    "→",
                    date
                )


        else:

            print(
                "\nInvalid sorting choice."
            )


    # --------------------------------
    # UNDO LAST ORGANIZATION
    # --------------------------------

    elif choice == "4":

        if len(history) == 0:

            print("\nNothing to undo.")

        else:

            print(
                "\n========== UNDO =========="
            )


            for source, destination in reversed(history):

                try:

                    shutil.move(
                        destination,
                        source
                    )

                    print(
                        "Restored:",
                        os.path.basename(source)
                    )

                except Exception as e:

                    print(
                        "❌ Could not restore:",
                        os.path.basename(source)
                    )

                    print(
                        "Reason:",
                        e
                    )


            history.clear()
            
            with open("history.json", "w") as file:
                json.dump(history, file, indent=4)

            print(
                "\nUndo completed!"
            )


    # --------------------------------
    # EXIT
    # --------------------------------

    elif choice == "5":

        print(
            "\nThank you for using Smart File Organizer!"
        )

        break


    # --------------------------------
    # INVALID MENU CHOICE
    # --------------------------------

    else:

        print(
            "\nInvalid choice. Please try again."
        )