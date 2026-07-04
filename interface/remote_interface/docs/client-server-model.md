# Client-Server Model for Remote Litter Collection

Explains the client-server architecture of the `remote_interface` Django project, specifically focusing on how remote robots can send litter collection events to the central server.

## Overview

The `remote_interface` project implements a client-server model where:

- **Server**: A Django web application that receives, processes, and stores litter collection data
- **Clients**: Remote robots that collect litter and send information about these collections to the server

## System Architecture

```
┌─────────────┐                  ┌─────────────────────────┐
│             │                  │                         │
│  Remote     │  HTTP POST       │                         │
│  Robot      ├─────────────────►│  Django Server          │
│  (Client)   │  JSON Data       │  (remote_interface)     │
│             │                  │                         │
└─────────────┘                  └─────────────────────────┘
                                           │
                                           │ Stores
                                           ▼
                                 ┌─────────────────────────┐
                                 │                         │
                                 │  Database               │
                                 │  (Collection Model)     │
                                 │                         │
                                 └─────────────────────────┘
```

## Data Model

The system uses a simple data model to store litter collection events:

### Collection Model

```python
class Collection(models.Model):
    class_label = models.CharField(max_length=255)  # Type of litter collected
    image = models.ImageField(upload_to='images/', null=True, blank=True)  # Optional image of the litter
    timestamp = models.DateTimeField(auto_now_add=True)  # When the collection occurred
```

Each collection record contains:
- The type of litter collected (e.g., "bottle", "can", etc.)
- An optional image of the collected item
- A timestamp of when the collection occurred

## API Endpoints

The server exposes the following API endpoints:

### 1. Log Collection Event

**Endpoint**: `/log_recieve`

**Method**: POST

**Request Format**:
```json
{
  "type": "litter_collection",
  "class_label": "bottle",
  "image": "base64_encoded_image_data"  // Optional
}
```
### 2. Get Collected Items

**Endpoint**: `/get_collected`

**Method**: GET

**Response Format**:
```json
[
  {
    "class_label": "bottle",
    "timestamp": "14:30:45"
  },
  {
    "class_label": "can",
    "timestamp": "14:35:12"
  }
]
```

## Client Implementation Guide

Client should:

### 1. Prepare the Collection Data

When a robot collects litter, it should:
1. Identify the type of litter (class_label)
2. Optionally capture an image of the litter
3. Format this data as a JSON object

### 2. Send the Data to the Server

Use an HTTP POST request to send the data to the server.