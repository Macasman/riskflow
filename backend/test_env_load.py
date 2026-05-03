from pathlib import Path
from dotenv import load_dotenv
import os

env_file = Path('.') / '.env'
print(f'Loading from: {env_file.absolute()}')
print(f'Exists: {env_file.exists()}')

load_dotenv(env_file)

print(f'\nAfter load_dotenv:')
print(f'DB_USER: {os.getenv("DB_USER")}')
print(f'DB_PASSWORD: {os.getenv("DB_PASSWORD")}')
print(f'DB_HOST: {os.getenv("DB_HOST")}')
print(f'DB_PORT: {os.getenv("DB_PORT")}')
