# User Management and Robot Association

Outlines the extension of the `remote_interface` Django project to include user registration, authentication, and robot association features. It explains how robots will report back to specific users using a key-based system.

This additional features are at the request of the client.

## Overview

The extended system will:

1. Allow users to register and authenticate
2. Enable users to register robots under their account
3. Provide each robot with a unique API key linked to a specific user
4. Allow robots to send litter collection data to the server using this API key
5. Display robot-specific collection data on the user's dashboard

## System Architecture

```
┌─────────────┐                  ┌─────────────────────────┐                  ┌─────────────┐
│             │                  │                         │                  │             │
│  Remote     │  HTTP POST       │                         │    Authenticate  │  User       │
│  Robot      ├─────────────────►│  Django Server          │◄────────────────┤  Browser    │
│  (Client)   │  + API Key       │  (remote_interface)     │                  │  Interface  │
│             │                  │                         ├─────────────────►│             │
└─────────────┘                  └─────────────────────────┘    User Data     └─────────────┘
                                           │
                                           │ Stores
                                           ▼
                                 ┌─────────────────────────┐
                                 │                         │
                                 │  Database               │
                                 │  - Users                │
                                 │  - Robots               │
                                 │  - Collections          │
                                 │                         │
                                 └─────────────────────────┘
```

## Data Models

The system will require additional models to support user management and robot association:

### User Model

Django's built-in `User` model will be used for authentication and user management.

### Robot Model

```python
class Robot(models.Model):
    name = models.CharField(max_length=255)
    api_key = models.CharField(max_length=64, unique=True)  # Unique API key for authentication
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='robots')
    created_at = models.DateTimeField(auto_now_add=True)
    last_active = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.owner.username})"
    
    def generate_api_key(self):
        """Generate a unique API key for this robot"""
        import secrets
        self.api_key = secrets.token_hex(32)
        self.save()
```

### Extended Collection Model

The existing `Collection` model will be extended to include a reference to the robot:

```python
class Collection(models.Model):
    class_label = models.CharField(max_length=255)
    image = models.ImageField(upload_to='images/', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    robot = models.ForeignKey(Robot, on_delete=models.CASCADE, related_name='collections')
    
    def __str__(self):
        return f"{self.class_label} collected by {self.robot.name}"
```

## Authentication System

### User Registration and Login

The system will implement standard Django authentication views for:
- User registration
- Login/logout
- Password reset
- Profile management

### Robot Registration

Once logged in, users can:
1. Register new robots through a web interface
2. Generate unique API keys for each robot
3. View and manage their registered robots

## API Endpoints

### 1. User Authentication Endpoints

**Registration**:
- **Endpoint**: `/accounts/register/`
- **Method**: POST
- **Purpose**: Register a new user account

**Login**:
- **Endpoint**: `/accounts/login/`
- **Method**: POST
- **Purpose**: Authenticate a user and create a session

**Logout**:
- **Endpoint**: `/accounts/logout/`
- **Method**: GET/POST
- **Purpose**: End a user's session

### 2. Robot Management Endpoints

**List Robots**:
- **Endpoint**: `/robots/`
- **Method**: GET
- **Purpose**: List all robots owned by the authenticated user

**Register Robot**:
- **Endpoint**: `/robots/register/`
- **Method**: POST
- **Purpose**: Register a new robot under the authenticated user

**Generate API Key**:
- **Endpoint**: `/robots/<robot_id>/generate_key/`
- **Method**: POST
- **Purpose**: Generate a new API key for a specific robot

### 3. Modified Collection Endpoint

**Log Collection Event**:
- **Endpoint**: `/log_receive/`
- **Method**: POST
- **Headers**: `X-API-Key: <robot_api_key>`
- **Purpose**: Log a collection event from a specific robot

**Request Format**:
```json
{
  "type": "litter_collection",
  "class_label": "bottle",
  "image": "base64_encoded_image_data"  // Optional
}
```

**Get User's Collections**:
- **Endpoint**: `/collections/`
- **Method**: GET
- **Purpose**: Get all collections from robots owned by the authenticated user
