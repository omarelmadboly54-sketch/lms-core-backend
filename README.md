<<<<<<< HEAD
Book Progress Tracker API
A lightweight, high-performance backend API designed for Library Management Systems (LMS) and reading platforms. This system allows authenticated users to seamlessly log, update, and manage their personal reading progression across an entire library database without losing historical data.

🚀 Key Features
User Data Isolation: Automatically filters content so logged-in users can only access, view, and modify their personal tracking data.

Smart Progress Validation: Implements backend guards to prevent invalid tracking (e.g., preventing users from inputting a current page that exceeds a book's total pages).

Automated Status Calculation: Dynamically manages reading states (To Read, Reading, Completed) based on user interaction, eliminating manual status selection.

History Preservation: Employs a non-deletion design pattern. User reading histories are maintained structurally in the database rather than purged, enabling future analytics tracking.

🛠️ Technical Stack
Framework: FastAPI

ORM: SQLAlchemy (PostgreSQL driver)

Data Validation & Serialization: Pydantic v2

Security: JWT (JSON Web Tokens) via OAuth2 password bearer schemes

Configuration: Secure .env environment isolation utilizing Pydantic-Settings


 📐Architectural Structure
Architectural Note: > This iteration of the project intentionally utilizes a Direct Router-to-Model architecture. Business logic, data transformation, validation, and database querying are consolidated directly inside the FastAPI router endpoints.

Repositories, Services, and Controllers were explicitly omitted in this phase to keep data processing highly direct and lightweight. This codebase serves as the structural baseline before refactoring into a decoupled 3-tier architecture (Repository-Service-Controller pattern) in future iterations.

This is ready to copy and paste right into your project files, bro! It frames your design choices perfectly and shows any developer exactly what you built.
=======
# lms-core-backend
A FastAPI and SQLAlchemy backend API for tracking user reading progress with built-in validation and data isolation.
>>>>>>> 7dd02da302f91bc1913f723a2c6acf78374d660e
