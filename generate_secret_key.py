"""Generate a new Django SECRET_KEY for production"""
from django.core.management.utils import get_random_secret_key

if __name__ == '__main__':
    secret_key = get_random_secret_key()
    print("\n" + "=" * 60)
    print("Your new SECRET_KEY:")
    print("=" * 60)
    print(f"\n{secret_key}\n")
    print("=" * 60)
    print("\nAdd this to your .env file or hosting environment variables:")
    print(f"SECRET_KEY={secret_key}\n")


