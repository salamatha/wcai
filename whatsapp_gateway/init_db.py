"""
Database initialization script.
Creates tables and optionally a default admin user.
"""

from database import init_db, SessionLocal
from db_models import User
from auth import get_password_hash
import os

def create_default_admin():
    """Create default admin user if it doesn't exist."""
    db = SessionLocal()
    try:
        admin_email = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@example.com")
        admin_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
        
        existing_user = db.query(User).filter(User.email == admin_email).first()
        if not existing_user:
            admin_user = User(
                email=admin_email,
                password_hash=get_password_hash(admin_password),
                role="admin",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print(f"✅ Created default admin user:")
            print(f"   Email: {admin_email}")
            print(f"   Password: {admin_password}")
            print(f"   ⚠️  Please change the password after first login!")
        else:
            print(f"ℹ️  Admin user already exists: {admin_email}")
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("✅ Database initialized")
    
    print("\nCreating default admin user...")
    create_default_admin()
    print("\n✅ Setup complete!")

