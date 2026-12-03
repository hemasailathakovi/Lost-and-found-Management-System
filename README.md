# Findora - Lost & Found Portal

An AI-powered lost and found portal with image matching using CLIP (Contrastive Language-Image Pre-training) and cosine similarity for finding matches between lost and found items.

## Features

- **User Authentication**: Register and login with JWT-based authentication
- **Item Reporting**: Report lost or found items with images
- **AI-Powered Matching**: CLIP-based image embedding and cosine similarity matching
- **Claim System**: Users can claim items they believe belong to them
- **Admin Verification**: Admins can approve or reject claims
- **Clean Architecture**: Follows Clean Architecture principles with separation of concerns

## Technology Stack

- **Backend**: Python FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI/ML**: CLIP for image embeddings
- **Similarity**: Cosine similarity for matching
- **Authentication**: JWT tokens
- **Image Processing**: Pillow
- **API Documentation**: Swagger/OpenAPI

## Project Structure

```
findora/
├── app/
│   ├── main.py                      # FastAPI application entry point
│   ├── domain/                      # Business logic layer
│   │   ├── entities/               # Domain entities (User, Item, Claim)
│   │   └── repositories/           # Repository interfaces
│   ├── application/                # Application layer
│   │   ├── use_cases/             # Business use cases
│   │   └── services/              # Application services (matching)
│   ├── infrastructure/            # Infrastructure layer
│   │   ├── database/              # Database models and configuration
│   │   ├── repositories/          # SQLAlchemy repository implementations
│   │   └── ai/                    # AI services (CLIP embedding)
│   ├── presentation/              # Presentation layer
│   │   ├── routes/                # API routes
│   │   └── schemas/               # Pydantic schemas
│   └── core/                      # Core functionality
│       ├── config.py              # Configuration
│       ├── security.py            # Security (JWT, password hashing)
│       └── exceptions.py          # Custom exceptions
├── tests/                         # Test files
├── uploads/                       # Uploaded images
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables
└── README.md                      # This file
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd findora
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Unix/macOS:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   - Create a database named `findora`
   - Update the `DATABASE_URL` in `.env` file with your database credentials

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Running the Application

1. **Start the server**
   ```bash
   python -m app.main
   ```
   Or using uvicorn directly:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access API documentation**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login and get JWT token

### Items
- `POST /api/v1/items/` - Create a new item (lost/found)
- `GET /api/v1/items/` - Get all items
- `GET /api/v1/items/{item_id}` - Get a specific item
- `PUT /api/v1/items/{item_id}` - Update an item
- `DELETE /api/v1/items/{item_id}` - Delete an item

### Matching
- `POST /api/v1/matches/search` - Search for matching items using image

### Claims
- `POST /api/v1/claims/` - Create a claim for an item
- `GET /api/v1/claims/` - Get all claims
- `GET /api/v1/claims/{claim_id}` - Get a specific claim

### Admin
- `GET /api/v1/admin/items` - Get all items (admin view)
- `GET /api/v1/admin/claims` - Get all claims (admin view)
- `PUT /api/v1/admin/claims/{claim_id}/approve` - Approve a claim
- `PUT /api/v1/admin/claims/{claim_id}/reject` - Reject a claim
- `PUT /api/v1/admin/items/{item_id}/returned` - Mark item as returned

## Architecture Overview

### Clean Architecture Layers

1. **Domain Layer**: Contains business entities and repository interfaces
   - No dependencies on external frameworks
   - Pure business logic

2. **Application Layer**: Contains use cases and application services
   - Orchestrates business logic
   - Depends on domain layer

3. **Infrastructure Layer**: Implements external dependencies
   - Database (SQLAlchemy)
   - AI services (CLIP)
   - File storage

4. **Presentation Layer**: API endpoints and schemas
   - FastAPI routes
   - Pydantic schemas for request/response validation

### How Matching Works

1. User uploads an image of a lost/found item
2. CLIP model converts the image into a 512-dimensional embedding vector
3. The system compares this embedding with stored item embeddings using cosine similarity
4. Results are ranked by similarity score and returned as potential matches
5. Users can review matches and create claims
6. Admins verify claims and approve/reject them

## Database Schema

### Users
- id (PK)
- name
- email (unique)
- password_hash
- role (user/admin)
- created_at

### Items
- id (PK)
- user_id (FK)
- item_type (lost/found)
- name
- category
- description
- location
- date
- image_path
- embedding (array of floats)
- status (active/claimed/returned)
- created_at

### Claims
- id (PK)
- item_id (FK)
- claimant_id (FK)
- status (pending/approved/rejected)
- message
- created_at
- verified_at

## Testing

Run tests using pytest:
```bash
pytest tests/
```

## Future Enhancements

- **Vector Database**: Implement pgvector for efficient similarity search
- **Real-time Notifications**: WebSocket support for claim updates
- **Email Notifications**: Email alerts for claim status changes
- **Advanced Filtering**: Location-based and time-based filtering
- **Multi-language Support**: Internationalization
- **Mobile App**: React Native or Flutter mobile application

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License.

## Contact

For questions or support, please open an issue on GitHub.
