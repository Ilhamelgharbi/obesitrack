import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.db import get_db

client = TestClient(app)

def test_health_db_success():
    """Test database health check with successful connection"""
    # Mock the database session
    mock_db = Mock(spec=Session)
    mock_db.execute.return_value = None  # Simulate successful query
    
    # Override the get_db dependency
    app.dependency_overrides[get_db] = lambda: mock_db
    
    try:
        response = client.get("/health/db")
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "message": "Database successful"}
        mock_db.execute.assert_called_once()
    finally:
        # Clean up the override
        app.dependency_overrides.clear()

def test_health_db_failure():
    """Test database health check with connection failure"""
    # Mock the database session to raise an exception
    mock_db = Mock(spec=Session)
    mock_db.execute.side_effect = SQLAlchemyError("Connection failed")
    
    # Override the get_db dependency
    app.dependency_overrides[get_db] = lambda: mock_db
    
    try:
        response = client.get("/health/db")
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["status"] == "error"
        assert "Connection failed" in response_data["message"]
        mock_db.execute.assert_called_once()
    finally:
        # Clean up the override
        app.dependency_overrides.clear()

def test_health_db_generic_exception():
    """Test database health check with generic exception"""
    # Mock the database session to raise a generic exception
    mock_db = Mock(spec=Session)
    mock_db.execute.side_effect = Exception("Generic error")
    
    # Override the get_db dependency
    app.dependency_overrides[get_db] = lambda: mock_db
    
    try:
        response = client.get("/health/db")
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["status"] == "error"
        assert "Generic error" in response_data["message"]
        mock_db.execute.assert_called_once()
    finally:
        # Clean up the override
        app.dependency_overrides.clear()
