from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()
password = "secure_password" # This is a placeholder.
hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
print(f"Password: {password}")
print(f"Hash: {hashed_password}")
