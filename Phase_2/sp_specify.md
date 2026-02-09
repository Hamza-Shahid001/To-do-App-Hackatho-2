# Phase 2: Full-Stack Web Todo Application - Specification

Based on the "Specification Constitution for Phase 2" and following the spec-driven development methodology, this document outlines the detailed requirements for Phase 2 of the To-Do application development.

## Overview
Phase 2 transforms the in-memory console application into a full-stack web application with multi-user support, persistent storage, and a responsive frontend. This phase implements the backend API, authentication system, and frontend UI.

## Objectives
- Implement a multi-user, persistent, web-based todo system
- Create a RESTful API using FastAPI and SQLModel
- Develop a responsive frontend using Next.js
- Integrate authentication using Better Auth
- Connect to Neon Serverless PostgreSQL for data persistence

## Backend Specifications

### Technology Stack
- Python 3.13+
- FastAPI framework
- SQLModel ORM
- Neon Serverless PostgreSQL
- Pydantic for data validation

### Database Schema
- User table with fields: id, email, name, created_at
- Task table with fields: id, title, description, completed, user_id, created_at, updated_at
- Proper foreign key relationship between User and Task tables

### API Endpoints
Following the exact patterns specified in the constitution:

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| GET | /api/{user_id}/tasks | List tasks for a user | None | Array of task objects |
| POST | /api/{user_id}/tasks | Create a new task | {title, description?} | Created task object |
| GET | /api/{user_id}/tasks/{id} | Get a specific task | None | Task object |
| PUT | /api/{user_id}/tasks/{id} | Update a specific task | {title?, description?, completed?} | Updated task object |
| DELETE | /api/{user_id}/tasks/{id} | Delete a specific task | None | Success message |
| PATCH | /api/{user_id}/tasks/{id}/complete | Toggle task completion status | {completed} | Updated task object |

### Authentication
- Implement Better Auth for user registration and login
- All API endpoints require authentication except for auth endpoints
- Proper authorization checks to ensure users can only access their own tasks
- Secure session management

### Error Handling
- Consistent error response format
- Proper HTTP status codes
- Validation error handling
- Database error handling

## Frontend Specifications

### Technology Stack
- Next.js 16+ with App Router
- TypeScript
- Tailwind CSS or similar styling solution
- Client-side state management

### Pages and Components
- Landing/Home page with call-to-action for sign-in
- Authentication pages (sign-up, sign-in)
- Dashboard showing user's tasks
- Task management components (add, edit, delete, mark complete)
- Responsive layout for mobile and desktop

### API Integration
- Implement API client to communicate with backend
- Handle authentication tokens
- Error handling for API calls
- Loading states for user feedback

### User Experience
- Intuitive task management interface
- Real-time updates when tasks are added/modified
- Clear visual indicators for task completion status
- Responsive design that works on all device sizes

## Implementation Requirements

### File Structure
```
src/
├── backend/
│   ├── main.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── task.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── auth_handler.py
│   └── database/
│       ├── __init__.py
│       └── database.py
└── frontend/
    ├── app/
    │   ├── (auth)/
    │   │   ├── login/
    │   │   └── register/
    │   ├── dashboard/
    │   ├── globals.css
    │   ├── layout.tsx
    │   └── page.tsx
    ├── components/
    │   ├── TaskForm/
    │   ├── TaskItem/
    │   ├── TaskList/
    │   └── Navbar/
    ├── lib/
    │   └── api.ts
    └── types/
        └── index.ts
```

### Dependencies
Backend:
- fastapi
- uvicorn
- sqlmodel
- psycopg2-binary (or asyncpg)
- python-multipart
- python-jose[cryptography]
- passlib[bcrypt]
- better-auth

Frontend:
- next
- react
- react-dom
- typescript
- tailwindcss
- axios (or similar for API calls)

## Testing Requirements
- Unit tests for backend API endpoints
- Integration tests for database operations
- Component tests for frontend components
- End-to-end tests for critical user flows
- Minimum 80% code coverage for backend logic

## Deployment Considerations
- Environment variables for configuration
- Separate configurations for development, staging, and production
- Database migration setup
- Static asset optimization for frontend

## Acceptance Criteria
- [ ] All 5 basic todo operations work through the web interface
- [ ] Multi-user authentication implemented with Better Auth
- [ ] Data persists in Neon Serverless PostgreSQL
- [ ] All API endpoints follow the specified patterns
- [ ] Frontend consumes all API endpoints correctly
- [ ] Responsive design works on mobile and desktop
- [ ] Proper authorization ensures users can only access their own tasks
- [ ] Error handling implemented consistently
- [ ] Tests cover critical functionality