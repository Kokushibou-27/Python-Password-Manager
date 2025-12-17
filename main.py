from cryptography.fernet import Fernet
import os
import getpass  # Used to hide password input

PASSWORDS_FILE = "passwords.txt"
KEY_FILE = "key.key"


def load_key():
    if not os.path.exists(KEY_FILE):
        print("Generating new encryption key...")
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as key_file:
            key_file.write(key)
    else:
        with open(KEY_FILE, "rb") as key_file:
            key = key_file.read()
    return key

def load_passwords(filename):
    passwords = {}
    # Check if file exists before trying to read
    if not os.path.exists(filename):
        return passwords

    with open(filename, "r") as f:
        for line in f:
            try:
                # Split only on the first colon
                site, enc_pass = line.strip().split(":", 1)
                passwords[site] = enc_pass
            except ValueError:
                continue
    return passwords

def new_entry(filename, fernet_instance):
    site = input("Enter site name: ").strip().lower()
    
    passwords = load_passwords(filename)
    if site in passwords:
        print("Error: This site already has a stored password.")
        return

    password = getpass.getpass("Enter password (hidden): ")
    
    # Encrypt the password
    encrypted = fernet_instance.encrypt(password.encode()).decode()

    with open(filename, "a") as f:
        f.write(f"{site}:{encrypted}\n")
    print(f"Password for {site} saved successfully!")

def retrieve_password(filename, fernet_instance):
    site = input("Enter site name to retrieve password: ").strip().lower()

    passwords = load_passwords(filename)

    if site not in passwords:
        print("No password stored for this site.")
        return

    try:
        encrypted = passwords[site]
        decrypted = fernet_instance.decrypt(encrypted.encode()).decode()
        print(f"Password for {site}: {decrypted}")
    except Exception as e:
        print("Error decrypting password. The key might have changed.")

def main():
    # 1. Load the key
    key = load_key()
    # 2. Create the Fernet instance
    fernet = Fernet(key)

    while True:
        print("\n Password Manager")
        print("1. Add new password")
        print("2. Retrieve password")
        print("3. Exit")
        option = input("Enter option: ")

        if option == "1":
            new_entry(PASSWORDS_FILE, fernet)
        elif option == "2":
            retrieve_password(PASSWORDS_FILE, fernet)
        elif option == "3":
            print("Exiting...")
            break
        else:
            print("Invalid option, please try again.")

if __name__ == "__main__":
    main()