# Real Estate Virtual Tour Generator

AI-powered platform that transforms property photographs, floor plans, and listing descriptions into engaging walkthrough videos with realistic movement, ambient audio, and professional presentation.

## Features

### Core Capabilities

- **Spatial Intelligence Engine**: Analyzes property images to understand room types, spatial relationships, and optimal camera movements
- **Property Feature Identification**: Computer vision detects key features like appliances, fixtures, architectural details, and views
- **Tour Path Planning**: Automatically plans optimal tour sequences based on property layout and feature importance
- **Video Generation**: Creates professional Ken Burns-style videos with smooth transitions and text overlays
- **Ambient Audio System**: Generates appropriate background music and ambient sounds
- **Style Customization**: Multiple presentation styles (Luxury, Modern, Classic, Family, Cinematic, etc.)
- **Batch Processing**: Generate multiple tours efficiently with consistent quality
- **MLS Integration**: Import listings directly from Multiple Listing Services
- **Platform Publishing**: Publish tours to Zillow, YouTube, Vimeo, and other platforms

### Presentation Styles

- **Luxury**: Elegant and sophisticated with slow pacing and classical music
- **Modern**: Clean and contemporary with smooth transitions
- **Classic**: Timeless and traditional with warm tones
- **Family**: Warm and inviting for family homes
- **Investment**: Professional and concise for investors
- **Cinematic**: Dramatic and immersive with dynamic movements

## Architecture

```
├── backend/
│   ├── api/                 # FastAPI routes and dependencies
│   │   └── routes/          # API endpoint handlers
│   ├── engines/             # Core processing engines
│   │   ├── spatial_intelligence.py
│   │   ├── feature_identification.py
│   │   ├── tour_planning.py
│   │   ├── video_generation.py
│   │   ├── audio_system.py
│   │   └── style_customization.py
│   ├── models/              # SQLAlchemy database models
│   ├── schemas/             # Pydantic validation schemas
│   ├── services/            # Business logic services
│   └── tasks/               # Celery background tasks
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API service layer
│   │   └── store/           # Zustand state management
│   └── public/
└── requirements.txt
```

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- Redis (for task queue)
- FFmpeg (for video processing)

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/your-repo/real-estate-virtual-tour-generator.git
cd real-estate-virtual-tour-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the backend server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### Celery Worker (for background processing)

```bash
# Start Celery worker
celery -A backend.tasks.celery_app worker --loglevel=info --queues=tours,batch
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite+aiosqlite:///./virtual_tours.db` |
| `REDIS_URL` | Redis connection for task queue | `redis://localhost:6379/0` |
| `SECRET_KEY` | Application secret key | Change in production |
| `JWT_SECRET_KEY` | JWT signing key | Change in production |
| `UPLOAD_DIR` | Directory for uploaded files | `./uploads` |
| `OUTPUT_DIR` | Directory for generated videos | `./outputs` |
| `DEFAULT_VIDEO_WIDTH` | Output video width | `1920` |
| `DEFAULT_VIDEO_HEIGHT` | Output video height | `1080` |
| `DEFAULT_FPS` | Output video frame rate | `30` |

## API Documentation

Once the server is running, access the API documentation at:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token

#### Properties
- `GET /api/properties` - List properties
- `POST /api/properties` - Create property
- `POST /api/properties/{id}/images` - Upload images
- `POST /api/properties/{id}/analyze` - Analyze property images

#### Tours
- `POST /api/tours/generate` - Generate virtual tour
- `GET /api/tours` - List tours
- `GET /api/tours/{id}/view` - View tour (public)
- `POST /api/tours/{id}/regenerate` - Regenerate tour

## Usage

### Basic Workflow

1. **Create Account**: Register as a real estate professional
2. **Add Property**: Enter property details and upload photos
3. **Upload Images**: Drag and drop property photos
4. **Analyze**: Run AI analysis to detect features and room types
5. **Configure Tour**: Select style, features to highlight, and options
6. **Generate**: Create the virtual tour video
7. **Share**: Download or publish to platforms

### Example API Usage

```python
import requests

# Login
response = requests.post('http://localhost:8000/api/auth/login', json={
    'email': 'agent@example.com',
    'password': 'password123'
})
token = response.json()['access_token']

headers = {'Authorization': f'Bearer {token}'}

# Create property
property_data = {
    'title': 'Beautiful Family Home',
    'address': '123 Main St',
    'city': 'Los Angeles',
    'state': 'CA',
    'zip_code': '90001',
    'price': 750000,
    'bedrooms': 4,
    'bathrooms': 2.5
}
response = requests.post(
    'http://localhost:8000/api/properties',
    json=property_data,
    headers=headers
)
property_id = response.json()['id']

# Upload images
with open('living_room.jpg', 'rb') as f:
    requests.post(
        f'http://localhost:8000/api/properties/{property_id}/images',
        files={'file': f},
        headers=headers
    )

# Generate tour
tour_request = {
    'property_id': property_id,
    'style_type': 'modern',
    'include_branding': True,
    'include_audio': True
}
response = requests.post(
    'http://localhost:8000/api/tours/generate',
    json=tour_request,
    headers=headers
)
tour_id = response.json()['id']
```

## Technology Stack

### Backend
- **FastAPI**: Modern async Python web framework
- **SQLAlchemy**: Async ORM for database operations
- **OpenCV**: Computer vision and image processing
- **MoviePy**: Video editing and generation
- **Celery**: Distributed task queue
- **Pydantic**: Data validation

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first styling
- **React Query**: Server state management
- **Zustand**: Client state management
- **React Hook Form**: Form handling

### Infrastructure
- **PostgreSQL/SQLite**: Database
- **Redis**: Task queue broker
- **FFmpeg**: Video processing

## Development

### Running Tests

```bash
# Backend tests
pytest tests/ -v

# Frontend tests
cd frontend && npm test
```

### Code Style

```bash
# Format Python code
black backend/
isort backend/

# Lint TypeScript
cd frontend && npm run lint
```

## Deployment

### Docker

```dockerfile
# Build and run with Docker Compose
docker-compose up --build
```

### Production Considerations

- Use PostgreSQL for the database
- Set up Redis cluster for high availability
- Use S3 or similar for file storage
- Set up CDN for video delivery
- Configure proper SSL/TLS
- Set up monitoring and logging

## Business Model

- **Per-Tour Pricing**: Pay per generated tour
- **Subscription Plans**: Monthly allocations for consistent volume
- **Brokerage Licensing**: Enterprise plans for teams
- **Premium Features**: Advanced styles, custom music, extended duration

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For support and questions:
- Create an issue on GitHub
- Email: support@virtualtourgen.com

---

Built with AI by the Virtual Tour Generator Team
