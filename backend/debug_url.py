import os
import sys

from app.core.config import settings, DATABASE_URL

print("DATABASE_URL built:")
print(DATABASE_URL)
print("\n")
print("Components:")
print(f"  User: {settings.DB_USER}")
print(f"  Password: {settings.DB_PASSWORD}")
print(f"  Host: {settings.DB_HOST}")
print(f"  Port: {settings.DB_PORT}")
print(f"  Database: {settings.DB_NAME}")
print(f"  Driver: {settings.DB_DRIVER}")
