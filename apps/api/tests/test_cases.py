"""
Basic tests for Cases API endpoints
Run with: pytest tests/test_cases.py
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from uuid import uuid4

from app.main import app
from app.db.session import Base, get_db
from app.models.user import User
from app.models.case import Case
from app.models.enums import CaseType, CaseStatus, Priority

# Test database
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="function")
def test_db():
    """Create tables for each test and drop them after"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Create test user
    user = User(
        id=uuid4(),
        email="test@trackwise.app",
        name="Test User"
    )
    db.add(user)
    db.commit()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_health_endpoint():
    """Test basic health check"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_case(test_db):
    """Test creating a new case"""
    response = client.post(
        "/api/v1/cases",
        json={
            "title": "Test dispute case",
            "type": "DISPUTE",
            "priority": "HIGH",
            "merchantName": "Test Merchant"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test dispute case"
    assert data["type"] == "DISPUTE"
    assert data["status"] == "OPEN"
    assert data["priority"] == "HIGH"
    assert data["merchantName"] == "Test Merchant"
    assert "id" in data


def test_list_cases(test_db):
    """Test listing cases with pagination"""
    # Create some test cases
    user = test_db.query(User).first()
    
    for i in range(3):
        case = Case(
            user_id=user.id,
            title=f"Test Case {i}",
            type=CaseType.BILL,
            status=CaseStatus.OPEN,
            priority=Priority.MEDIUM
        )
        test_db.add(case)
    test_db.commit()
    
    response = client.get("/api/v1/cases")
    assert response.status_code == 200
    
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 3
    assert len(data["items"]) == 3


def test_list_cases_with_filters(test_db):
    """Test filtering cases by status"""
    user = test_db.query(User).first()
    
    # Create cases with different statuses
    case1 = Case(
        user_id=user.id,
        title="Open Case",
        type=CaseType.BILL,
        status=CaseStatus.OPEN,
        priority=Priority.LOW
    )
    case2 = Case(
        user_id=user.id,
        title="Done Case",
        type=CaseType.BILL,
        status=CaseStatus.DONE,
        priority=Priority.LOW
    )
    test_db.add(case1)
    test_db.add(case2)
    test_db.commit()
    
    # Filter by status
    response = client.get("/api/v1/cases?status=OPEN")
    assert response.status_code == 200
    
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "OPEN"


def test_get_case(test_db):
    """Test getting a single case"""
    user = test_db.query(User).first()
    
    case = Case(
        user_id=user.id,
        title="Test Case",
        type=CaseType.RETURN,
        status=CaseStatus.OPEN,
        priority=Priority.HIGH
    )
    test_db.add(case)
    test_db.commit()
    test_db.refresh(case)
    
    response = client.get(f"/api/v1/cases/{case.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == str(case.id)
    assert data["title"] == "Test Case"


def test_update_case(test_db):
    """Test updating a case"""
    user = test_db.query(User).first()
    
    case = Case(
        user_id=user.id,
        title="Original Title",
        type=CaseType.DISPUTE,
        status=CaseStatus.OPEN,
        priority=Priority.LOW
    )
    test_db.add(case)
    test_db.commit()
    test_db.refresh(case)
    
    response = client.patch(
        f"/api/v1/cases/{case.id}",
        json={
            "title": "Updated Title",
            "status": "IN_PROGRESS"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "IN_PROGRESS"


def test_create_task_for_case(test_db):
    """Test creating a task for a case"""
    user = test_db.query(User).first()
    
    case = Case(
        user_id=user.id,
        title="Test Case",
        type=CaseType.BILL,
        status=CaseStatus.OPEN,
        priority=Priority.MEDIUM
    )
    test_db.add(case)
    test_db.commit()
    test_db.refresh(case)
    
    response = client.post(
        f"/api/v1/cases/{case.id}/tasks",
        json={
            "title": "Call customer service",
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Call customer service"
    assert data["caseId"] == str(case.id)
    assert data["status"] == "TODO"


def test_get_case_timeline(test_db):
    """Test getting case timeline"""
    user = test_db.query(User).first()
    
    case = Case(
        user_id=user.id,
        title="Test Case",
        type=CaseType.DISPUTE,
        status=CaseStatus.OPEN,
        priority=Priority.HIGH
    )
    test_db.add(case)
    test_db.commit()
    test_db.refresh(case)
    
    # Create a task
    client.post(
        f"/api/v1/cases/{case.id}/tasks",
        json={"title": "Test Task"}
    )
    
    # Get timeline
    response = client.get(f"/api/v1/cases/{case.id}/timeline")
    assert response.status_code == 200
    
    data = response.json()
    assert "items" in data
    assert "total" in data
    # Should have at least case creation event and task creation event
    assert data["total"] >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

