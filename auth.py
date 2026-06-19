import sqlite3
import bcrypt

DB_NAME = "interview.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# -----------------------------
# REGISTER USER
# -----------------------------
def register_user(username, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        hashed_password = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt()
        )

        cursor.execute(
            """
            INSERT INTO users(username,email,password)
            VALUES(?,?,?)
            """,
            (
                username,
                email,
                hashed_password.decode()
            )
        )

        conn.commit()

        return True, "Account Created Successfully"

    except sqlite3.IntegrityError:

        return False, "Email already exists"

    finally:

        conn.close()


# -----------------------------
# LOGIN USER
# -----------------------------
def login_user(email, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, username, email, password
        FROM users
        WHERE email=?
        """,
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    if not user:
        return None

    stored_password = user[3]

    if bcrypt.checkpw(
        password.encode(),
        stored_password.encode()
    ):

        return {
            "id": user[0],
            "username": user[1],
            "email": user[2]
        }

    return None


# -----------------------------
# TEST
# -----------------------------
if __name__ == "__main__":

    print("\n=== AUTH TEST ===")

    while True:

        print("\n1. Signup")
        print("2. Login")
        print("3. Exit")

        choice = input("\nEnter Choice: ")

        if choice == "1":

            username = input("Username: ")
            email = input("Email: ")
            password = input("Password: ")

            success, msg = register_user(
                username,
                email,
                password
            )

            print(msg)

        elif choice == "2":

            email = input("Email: ")
            password = input("Password: ")

            user = login_user(
                email,
                password
            )

            if user:
                print(f"\nWelcome {user['username']}")
            else:
                print("\nInvalid Credentials")

        elif choice == "3":
            break