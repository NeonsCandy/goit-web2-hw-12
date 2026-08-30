from sqlalchemy.orm import Session
from datetime import date, timedelta
import models, schemas
from auth import get_password_hash

def get_contacts(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Contact).filter(models.Contact.user_id == user_id).offset(skip).limit(limit).all()

def get_contact(db: Session, contact_id: int, user_id: int):
    return db.query(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == user_id).first()

def create_contact(db: Session, contact: schemas.ContactCreate, user_id: int):
    db_contact = models.Contact(**contact.model_dump(), user_id=user_id) # Додаємо user_id!
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def update_contact(db: Session, contact_id: int, contact_update: schemas.ContactCreate, user_id: int):
    db_contact = get_contact(db, contact_id, user_id)
    if db_contact:
        for key, value in contact_update.model_dump().items():
            setattr(db_contact, key, value)
        db.commit()
        db.refresh(db_contact)
    return db_contact

def delete_contact(db: Session, contact_id: int, user_id: int):
    db_contact = get_contact(db, contact_id, user_id)
    if db_contact:
        db.delete(db_contact)
        db.commit()
    return db_contact

def search_contacts(db: Session, query: str, user_id: int):
    return db.query(models.Contact).filter(
        models.Contact.user_id == user_id, # Фільтр власника
        (models.Contact.first_name.ilike(f"%{query}%")) |
        (models.Contact.last_name.ilike(f"%{query}%")) |
        (models.Contact.email.ilike(f"%{query}%"))
    ).all()

def get_upcoming_birthdays(db: Session, user_id: int):
    contacts = db.query(models.Contact).filter(models.Contact.user_id == user_id).all()
    today = date.today()
    next_week = today + timedelta(days=7)
    
    upcoming = []
    for contact in contacts:
        if contact.birthday:
            try:
                bday_this_year = contact.birthday.replace(year=today.year)
            except ValueError:
                bday_this_year = contact.birthday.replace(year=today.year, day=28)
                
            if today <= bday_this_year <= next_week:
                upcoming.append(contact)
            elif today.month == 12 and bday_this_year < today:
                bday_next_year = bday_this_year.replace(year=today.year + 1)
                if today <= bday_next_year <= next_week:
                    upcoming.append(contact)
                    
    return upcoming

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user