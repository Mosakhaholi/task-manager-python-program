import datetime
import os

# ==========================================
# HELPER FUNCTIONS
# ==========================================


def load_users():
    """Loads all registered users into a dictionary."""
    users = {}
    if os.path.exists("users.txt"):
        with open("users.txt", "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    # Handles both ',' and ', ' consistently
                    username, password = line.strip().split(",")
                    users[username.strip()] = password.strip()
    return users


def save_user(username, password):
    """Appends a newly registered user to the user text file."""
    with open("users.txt", "a", encoding="utf-8") as f:
        # Maintained consistent ', ' spacing format
        f.write(f"{username}, {password}\n")


def load_tasks():
    """Loads all system tasks from file into a list of lists."""
    tasks = []
    if os.path.exists("tasks.txt"):
        with open("tasks.txt", "r", encoding="utf-8") as f:
            for line in f:
                # Safely filters out blank lines
                if line.strip():
                    # Strip spaces from each element for formatting consistency
                    task_data = [item.strip() for item in line.strip().split(",")]
                    tasks.append(task_data)
    return tasks


def save_task(task_line):
    """Appends a single task entry string to the task file."""
    with open("tasks.txt", "a", encoding="utf-8") as f:
        f.write(f"{task_line}\n")


def write_task(tasks):
    """Overwrites the main tasks file with an updated list of tasks."""
    with open("tasks.txt", "w", encoding="utf-8") as f:
        for task in tasks:
            # Ensures uniform format when rewriting data
            f.write(", ".join(task) + "\n")


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================


def get_valid_date_input(prompt_text):
    """Ensures user inputs a correctly formatted date using (%d %b %y)."""
    while True:
        date_string = input(prompt_text).strip()
        try:
            datetime.datetime.strptime(date_string, "%d %b %y")
            return date_string
        except ValueError:
            # Split long string to stay under 79 characters
            print(
                "Error: Invalid date format. "
                "Please use the exact format (e.g., 25 Jan 18)."
            )


def get_valid_task_num(max_num):
    """Handles index choices defensively using standard loop control."""
    while True:
        try:
            choice = int(input("Enter task number (-1 to return to menu): "))
            if choice == -1:
                return -1
            elif 1 <= choice <= max_num:
                return choice
            else:
                print("Invalid task number, please try again.")
        except ValueError:
            print("Invalid input, please enter a valid number.")


# ==========================================
# CORE FUNCTIONALITY
# ==========================================


def login():
    """Handles initial session registration and verification loop."""
    users = load_users()
    while True:
        username = input("Enter username: ").strip()
        password = input("Enter password: ").strip()

        if username not in users:
            print("Error: Username not found. Please try again.")
        elif users[username] != password:
            print("Error: Incorrect password. Please try again.")
        else:
            print(f"Login successful! Welcome, {username}")
            return username


def register_users():
    """Admin-only loop to register a completely unique username profile."""
    users = load_users()
    while True:
        new_username = input("Enter new username: ").strip()
        if new_username in users:
            print("Error: Username already exists, please try again.")
            continue

        new_password = input("Enter new password: ")
        confirm_password = input("Confirm password: ")

        if new_password != confirm_password:
            print("Error: Passwords do not match, please try again.")
        else:
            save_user(new_username, new_password)
            print("User registered successfully!")
            break


def add_task(logged_in_user):
    """Creates a new task and applies rigorous date verification."""
    # Keep input prompt strings within line length limits
    assignee = input("Enter assignee username: ").strip()
    title = input("Enter the title of the task: ").strip()
    description = input("Enter the description of the task: ").strip()

    due_date = get_valid_date_input("Enter the due date (e.g., 25 Jan 18): ")
    assigned_date = datetime.datetime.now().strftime("%d %b %y")

    # OBSERVATION: Applied explicit ', ' delimiter matching the text file
    task_data = [
        logged_in_user, assignee, title, description,
        assigned_date, due_date, "No"
    ]
    save_task(", ".join(task_data))
    print("Task added successfully!")


def view_all_tasks():
    """Renders all parsed tasks stored in the system."""
    tasks = load_tasks()
    if not tasks:
        print("\nNo tasks found.")
    else:
        for i, task in enumerate(tasks, start=1):
            print(f"\nTask {i}:")
            print(f"  Assigned to: {task[1]}")
            print(f"  Title:       {task[2]}")
            print(f"  Description: {task[3]}")
            print(f"  Date Issued: {task[4]}")
            print(f"  Due Date:    {task[5]}")
            print(f"  Completed:   {task[6]}")


def view_my_tasks(current_user):
    """Displays task load specific to currently logged-in user."""
    tasks = load_tasks()
    user_tasks = [task for task in tasks if task[1] == current_user]

    if not user_tasks:
        print(f"\nNo tasks found for {current_user}.")
        return

    for i, task in enumerate(user_tasks, start=1):
        print(f"\nTask {i}: {', '.join(task)}")

    choice = get_valid_task_num(len(user_tasks))
    if choice == -1:
        return

    selected_task = user_tasks[choice - 1]
    if selected_task[-1].lower() == "yes":
        print("This task is already completed and cannot be edited.")
        return

    action = input("Enter 'c' to complete or 'e' to edit: ").lower().strip()
    if action == "c":
        selected_task[-1] = "yes"
    elif action == "e":
        new_assignee = input("Enter new assignee (or leave blank): ").strip()

        print("Leave blank to keep current date, or provide new date:")
        new_due_date = ""
        user_date_input = input("Enter new due date: ").strip()
        if user_date_input:
            try:
                datetime.datetime.strptime(user_date_input, "%d %b %y")
                new_due_date = user_date_input
            except ValueError:
                print("Invalid format. Keeping old due date.")

        if new_assignee:
            selected_task[1] = new_assignee
        if new_due_date:
            selected_task[5] = new_due_date

    # Sync modifications back to main system array list
    for i, task in enumerate(tasks):
        if task == user_tasks[choice - 1]:
            tasks[i] = selected_task
            break

    write_task(tasks)
    print("Task updated successfully!")


def view_completed_tasks():
    """Extracts and prints only completed items."""
    tasks = load_tasks()
    completed_tasks = [t for t in tasks if t[-1].lower() == "yes"]

    # OBSERVATION: Evaluates the array variable list instead of the function
    if not completed_tasks:
        print("\nNo completed tasks found.")
    else:
        for i, task in enumerate(completed_tasks, start=1):
            print(f"\nCompleted Task {i}: {', '.join(task)}")


def del_tasks():
    """Allows user to clear an entry from system logs."""
    tasks = load_tasks()
    if not tasks:
        print("\nNo tasks to delete.")
        return

    for i, task in enumerate(tasks, start=1):
        print(f"{i}. {', '.join(task)}")

    choice = get_valid_task_num(len(tasks))
    if choice == -1:
        return

    del tasks[choice - 1]
    write_task(tasks)
    print("Task deleted successfully!")


# ==========================================
# STATISTICS AND REPORT GENERATION
# ==========================================


def generate_reports():
    """Generates task_overview.txt and user_overview.txt metadata maps."""
    tasks = load_tasks()
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t[-1].lower() == "yes")
    incomplete_tasks = total_tasks - completed_tasks

    overdue_tasks = 0
    for t in tasks:
        if t[-1].lower() == "no":
            try:
                task_date = datetime.datetime.strptime(t[5].strip(), "%d %b %y")
                if task_date < datetime.datetime.now():
                    overdue_tasks += 1
            except (ValueError, IndexError):
                pass

    # OBSERVATION: Indented everything cleanly under 4 spaces inside function
    # Write Task Overview
    with open("task_overview.txt", "w", encoding="utf-8") as f:
        f.write(f"Total tasks: {total_tasks}\n")
        f.write(f"Completed tasks: {completed_tasks}\n")
        f.write(f"Incomplete tasks: {incomplete_tasks}\n")
        f.write(f"Overdue tasks: {overdue_tasks}\n")
        # Clean line lengths for inline calculations
        inc_pct = (incomplete_tasks / total_tasks * 100) if total_tasks else 0
        od_pct = (overdue_tasks / total_tasks * 100) if total_tasks else 0
        f.write(f"Incomplete %: {inc_pct:.2f}%\n")
        f.write(f"Overdue % : {od_pct:.2f}%\n")

    # Write User Overview
    users = load_users()
    with open("user_overview.txt", "w", encoding="utf-8") as f:
        f.write(f"Total users: {len(users)}\n")
        f.write(f"Total tasks: {total_tasks}\n")
        for user in users:
            user_tasks = [t for t in tasks if t[1] == user]
            total_user_tasks = len(user_tasks)
            comp_user_tasks = sum(1 for t in user_tasks if t[-1].lower() == "yes")
            inc_user_tasks = total_user_tasks - comp_user_tasks
            
            overdue_user_tasks = 0
            for t in user_tasks:
                if t[-1].lower() == "no":
                    try:
                        task_date = datetime.datetime.strptime(t[5].strip(), "%d %b %y")
                        if task_date < datetime.datetime.now():
                            overdue_user_tasks += 1
                    except (ValueError, IndexError):
                        pass

            # Formatted data calculation formulas for line length
            u_tasks_pct = ((total_user_tasks / total_user_tasks * 100)
                           if total_tasks else 0)
            u_comp_pct = ((comp_user_tasks / total_user_tasks * 100)
                          if total_user_tasks else 0)
            u_inc_pct = ((inc_user_tasks / total_user_tasks * 100)
                         if total_user_tasks else 0)
            u_od_pct = ((overdue_user_tasks / total_user_tasks * 100)
                        if total_user_tasks else 0)
 
            f.write(f"\nUser: {user}\n")
            f.write(f"Tasks assigned: {total_user_tasks}\n")
            f.write(f"% of total tasks: {u_tasks_pct:.2f}%\n")
            f.write(f"% completed: {u_comp_pct:.2f}%\n")
            f.write(f"% incomplete: {u_inc_pct:.2f}%\n")
            f.write(f"% overdue: {u_od_pct:.2f}%\n")
            
    print("Reports successfully generated as text files!")


def _print_report_file(filename, heading):
    """Format and output contents of generated summary reports cleanly."""
    print(f"\n==================== {heading} ====================")
    try:
        with open(filename, "r", encoding="utf-8") as f:
            print(f.read().strip())
    except FileNotFoundError:
        print(f"Error: {filename} data stream could not be loaded cleanly.")
    print("=" * (42 + len(heading)))


def display_statistics():
    """Validates document generation before printing tables to terminal."""
    if not os.path.exists("task_overview.txt") or not os.path.exists("user_overview.txt"):
        print("Report repositories missing! Compiling telemetry fields first.")
        generate_reports()

    _print_report_file("task_overview.txt", "TASK OVERVIEW")
    _print_report_file("user_overview.txt", "USER OVERVIEW")


def exit_program():
    """Gracefully terminates execution logs."""
    print("\nExiting program... Thank you for using Task Manager. Goodbye!")


# ==========================================
# USER INTERFACE AND FLOW ENGINE
# ==========================================


def display_menu(user):
    """Displays accessible operations dependent on permission profiles."""
    print("\nSELECT ONE OF THE FOLLOWING OPTIONS:")
    print("a  - add a task")
    print("va - view all tasks")
    print("vm - view my tasks")
    print("vc - view completed tasks")
    
    if user == "admin":
        print("r  - register a user")
        print("d  - delete a task")
        print("gr - generate reports")
        print("ds - display statistics")
        
    print("e  - exit program")


def main():
    current_user = login()

    while True:
        display_menu(current_user)
        choice = input("\nEnter your choice: ").strip().lower()

        if choice == "r" and current_user == "admin":
            register_users()
        elif choice == "d" and current_user == "admin":
            del_tasks()
        elif choice == "gr" and current_user == "admin":
            generate_reports()
        elif choice == "ds" and current_user == "admin":
            display_statistics()
        elif choice == "a":
            add_task(current_user)
        elif choice == "va":
            view_all_tasks()
        elif choice == "vm":
            view_my_tasks(current_user)
        elif choice == "vc":
            view_completed_tasks()
        elif choice == "e":
            exit_program()
            break
        else:
            print("Invalid or unauthorized choice. Please try again.")


if __name__ == "__main__":
    main()