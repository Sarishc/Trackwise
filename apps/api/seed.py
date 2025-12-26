#!/usr/bin/env python3
"""
Seed script for Trackwise database
Creates demo user and sample cases for local testing
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine, Base
from app.models.user import User
from app.models.case import Case
from app.models.task import Task
from app.models.case_state import CaseState
from app.models.event import Event
from app.models.enums import (
    CaseType, CaseStatus, Priority, TaskStatus,
    EventKind, StateStatus
)
from uuid import UUID
from datetime import datetime, timedelta


DEMO_USER_ID = UUID("00000000-0000-0000-0000-000000000001")


def create_demo_user(db: Session) -> User:
    """Create or get demo user"""
    user = db.query(User).filter(User.id == DEMO_USER_ID).first()
    
    if user:
        print(f"✓ Demo user already exists: {user.email}")
        return user
    
    user = User(
        id=DEMO_USER_ID,
        email="demo@trackwise.app",
        name="Demo User",
        avatar_url="https://api.dicebear.com/7.x/avataaars/svg?seed=demo"
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    print(f"✓ Created demo user: {user.email}")
    return user


def create_sample_cases(db: Session, user: User):
    """Create sample cases with tasks and states"""
    
    # Case 1: Phone bill dispute
    case1 = Case(
        user_id=user.id,
        title="Dispute excessive phone charges",
        type=CaseType.DISPUTE,
        status=CaseStatus.IN_PROGRESS,
        priority=Priority.HIGH,
        merchant_name="Verizon Wireless",
        external_refs={
            "gmail_thread_id": "thread_abc123",
            "transaction_id": "txn_987654"
        },
        metadata={
            "amount": "$150.00",
            "dispute_reason": "Unauthorized international charges"
        }
    )
    db.add(case1)
    db.flush()
    
    # Events for case 1
    db.add(Event(
        case_id=case1.id,
        kind=EventKind.CREATED,
        message="Case created: Dispute excessive phone charges",
        data={"case_type": "DISPUTE"}
    ))
    
    db.add(Event(
        case_id=case1.id,
        kind=EventKind.EMAIL_IMPORTED,
        message="Imported email from Verizon Wireless",
        data={"subject": "Your monthly bill", "from": "billing@verizon.com"}
    ))
    
    # States for case 1
    db.add(CaseState(
        case_id=case1.id,
        state_key="detected",
        state_status=StateStatus.COMPLETED,
        started_at=datetime.utcnow() - timedelta(days=5),
        ended_at=datetime.utcnow() - timedelta(days=4),
        notes="Detected unusual charges in monthly bill"
    ))
    
    db.add(CaseState(
        case_id=case1.id,
        state_key="negotiating",
        state_status=StateStatus.ACTIVE,
        started_at=datetime.utcnow() - timedelta(days=4),
        notes="Contacted customer service, awaiting resolution"
    ))
    
    # Tasks for case 1
    db.add(Task(
        case_id=case1.id,
        title="Call Verizon customer service",
        status=TaskStatus.DONE,
        payload={
            "script": "Request reversal of international charges from Nov 15-20",
            "completed_at": (datetime.utcnow() - timedelta(days=3)).isoformat()
        }
    ))
    
    db.add(Task(
        case_id=case1.id,
        title="Document all correspondence",
        status=TaskStatus.DOING,
        payload={
            "documents": ["email_thread.pdf", "call_recording_123.mp3"]
        }
    ))
    
    db.add(Task(
        case_id=case1.id,
        title="Follow up if no response by Dec 30",
        status=TaskStatus.TODO,
        due_at=datetime.utcnow() + timedelta(days=6)
    ))
    
    print(f"✓ Created case: {case1.title}")
    
    # Case 2: Insurance renewal reminder
    case2 = Case(
        user_id=user.id,
        title="Renew car insurance policy",
        type=CaseType.RENEWAL,
        status=CaseStatus.WAITING,
        priority=Priority.MEDIUM,
        merchant_name="State Farm Insurance",
        external_refs={
            "policy_number": "SF-12345-AUTO"
        },
        metadata={
            "renewal_date": "2025-01-15",
            "current_premium": "$1,200/year"
        }
    )
    db.add(case2)
    db.flush()
    
    # Events for case 2
    db.add(Event(
        case_id=case2.id,
        kind=EventKind.CREATED,
        message="Case created: Renew car insurance policy",
        data={"case_type": "RENEWAL"}
    ))
    
    db.add(Event(
        case_id=case2.id,
        kind=EventKind.REMINDER_SENT,
        message="Renewal reminder sent: Policy expires in 30 days",
        data={"days_until_expiry": 30}
    ))
    
    # State for case 2
    db.add(CaseState(
        case_id=case2.id,
        state_key="awaiting_quotes",
        state_status=StateStatus.ACTIVE,
        started_at=datetime.utcnow() - timedelta(days=10),
        notes="Gathering quotes from competitors"
    ))
    
    # Tasks for case 2
    db.add(Task(
        case_id=case2.id,
        title="Get quotes from Geico and Progressive",
        status=TaskStatus.DOING,
        due_at=datetime.utcnow() + timedelta(days=3),
        payload={
            "quote_urls": ["geico.com/quote", "progressive.com/quote"]
        }
    ))
    
    db.add(Task(
        case_id=case2.id,
        title="Compare coverage and prices",
        status=TaskStatus.TODO,
        due_at=datetime.utcnow() + timedelta(days=5)
    ))
    
    db.add(Task(
        case_id=case2.id,
        title="Make final decision and renew",
        status=TaskStatus.TODO,
        due_at=datetime.utcnow() + timedelta(days=14)
    ))
    
    print(f"✓ Created case: {case2.title}")
    
    # Case 3: Return defective product
    case3 = Case(
        user_id=user.id,
        title="Return defective wireless headphones",
        type=CaseType.RETURN,
        status=CaseStatus.OPEN,
        priority=Priority.LOW,
        merchant_name="Amazon",
        external_refs={
            "order_id": "AMZ-112-9876543",
            "product_asin": "B08XYZ1234"
        },
        metadata={
            "purchase_date": "2024-12-10",
            "issue": "Left earbud not working",
            "refund_amount": "$89.99"
        }
    )
    db.add(case3)
    db.flush()
    
    # Events for case 3
    db.add(Event(
        case_id=case3.id,
        kind=EventKind.CREATED,
        message="Case created: Return defective wireless headphones",
        data={"case_type": "RETURN"}
    ))
    
    # State for case 3
    db.add(CaseState(
        case_id=case3.id,
        state_key="initiated",
        state_status=StateStatus.ACTIVE,
        started_at=datetime.utcnow() - timedelta(days=1),
        notes="Started return process on Amazon"
    ))
    
    # Tasks for case 3
    db.add(Task(
        case_id=case3.id,
        title="Print return label",
        status=TaskStatus.TODO,
        payload={
            "label_url": "https://amazon.com/returns/label/xyz123"
        }
    ))
    
    db.add(Task(
        case_id=case3.id,
        title="Package and ship item",
        status=TaskStatus.TODO,
        due_at=datetime.utcnow() + timedelta(days=2)
    ))
    
    print(f"✓ Created case: {case3.title}")
    
    db.commit()


def main():
    """Main seeding function"""
    print("🌱 Seeding Trackwise database...")
    print()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create demo user
        user = create_demo_user(db)
        print()
        
        # Check if cases already exist
        existing_cases = db.query(Case).filter(Case.user_id == user.id).count()
        
        if existing_cases > 0:
            print(f"⚠ Found {existing_cases} existing cases for demo user")
            response = input("Delete existing cases and reseed? (y/N): ")
            
            if response.lower() == 'y':
                # Delete existing cases (cascade will delete related records)
                db.query(Case).filter(Case.user_id == user.id).delete()
                db.commit()
                print("✓ Deleted existing cases")
                print()
            else:
                print("✗ Skipping case creation")
                return
        
        # Create sample cases
        create_sample_cases(db, user)
        
        print()
        print("✅ Seeding complete!")
        print()
        print("Demo credentials:")
        print(f"  User ID: {user.id}")
        print(f"  Email: {user.email}")
        print()
        print("API endpoints:")
        print("  List cases: GET http://localhost:8000/api/v1/cases")
        print("  Case detail: GET http://localhost:8000/api/v1/cases/{case_id}")
        print("  Timeline: GET http://localhost:8000/api/v1/cases/{case_id}/timeline")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

