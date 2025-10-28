# AI Agents Platform

A comprehensive full-stack platform for automating business workflows using AI agents. The platform features a Python FastAPI backend with PostgreSQL and ChromaDB vector database, and a modern Next.js frontend with role-based access control.

## 🚀 Features

### AI Agents
1. **Lead Enrichment Agent** - Enriches lead data with company information, social profiles, and contact details
2. **Data Collection Agent** - Collects and aggregates data from websites, APIs, and RSS feeds
3. **Data Cleaning Agent** - Cleans, validates, and normalizes data
4. **Email Marketing Agent** - Creates and sends personalized email campaigns
5. **Content Generation Agent** - Generates AI-powered content for various purposes

### User Roles
- **Customer**: Access to all agents, leads, campaigns, and task management
- **Super Admin**: Full system control including user management and monitoring

### Core Capabilities
- JWT-based authentication
- Role-based access control
- Real-time task monitoring
- Vector database for semantic search
- Async task execution
- RESTful API architecture

## 📁 Project Structure

```
.
├── app/                      # Backend application
│   ├── agents/              # AI agent implementations
│   ├── api/                 # API routes
│   │   └── v1/             # API version 1
│   ├── core/               # Core utilities (config, logging, security)
│   ├── db/                 # Database connections
│   ├── models/             # SQLAlchemy models
│   └── schemas/            # Pydantic schemas
├── frontend/               # Next.js frontend application
│   ├── app/               # Next.js pages
│   ├── components/        # React components
│   └── lib/              # Frontend utilities
├── main.py               # FastAPI application entry point
├── requirements.txt      # Python dependencies
└── .env.example         # Environment variables template
```

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Vector DB**: ChromaDB
- **Task Queue**: Celery + Redis
- **AI/LLM**: OpenAI, Anthropic, LangChain
- **Authentication**: JWT (python-jose)
- **Web Scraping**: BeautifulSoup, Selenium, Playwright

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Date Handling**: date-fns

## 🚦 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL
- Redis (optional, for Celery)

### Backend Setup

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment variables**:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Initialize the database**:
```bash
# The database will be automatically initialized on first run
```

4. **Run the backend server**:
```bash
python main.py
# Or with uvicorn:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Configure environment**:
```bash
# .env.local is already created with:
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. **Run the development server**:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token

### User Management (Admin only)
- `GET /api/v1/users/` - List all users
- `GET /api/v1/users/me` - Get current user
- `POST /api/v1/users/` - Create user
- `PUT /api/v1/users/{id}` - Update user
- `DELETE /api/v1/users/{id}` - Delete user
- `POST /api/v1/users/{id}/toggle-superuser` - Toggle admin status
- `POST /api/v1/users/{id}/toggle-active` - Toggle active status

### Agents
- `GET /api/v1/agents/` - List all available agents
- `GET /api/v1/agents/{type}` - Get agent information
- `POST /api/v1/agents/execute` - Execute agent (async)
- `POST /api/v1/agents/execute-sync` - Execute agent (sync)

### Leads
- `GET /api/v1/leads/` - List leads
- `POST /api/v1/leads/` - Create lead
- `GET /api/v1/leads/{id}` - Get lead
- `PUT /api/v1/leads/{id}` - Update lead
- `DELETE /api/v1/leads/{id}` - Delete lead
- `POST /api/v1/leads/enrich` - Enrich lead data

### Campaigns
- `GET /api/v1/campaigns/` - List campaigns
- `POST /api/v1/campaigns/` - Create campaign
- `GET /api/v1/campaigns/{id}` - Get campaign
- `PUT /api/v1/campaigns/{id}` - Update campaign
- `DELETE /api/v1/campaigns/{id}` - Delete campaign
- `POST /api/v1/campaigns/{id}/start` - Start campaign
- `POST /api/v1/campaigns/{id}/pause` - Pause campaign

### Tasks
- `GET /api/v1/tasks/` - List tasks
- `GET /api/v1/tasks/{id}` - Get task
- `DELETE /api/v1/tasks/{id}` - Delete task
- `POST /api/v1/tasks/{id}/cancel` - Cancel task
- `GET /api/v1/tasks/stats/summary` - Get task statistics

## 🔐 Authentication Flow

1. User registers or logs in
2. Backend returns JWT access token
3. Frontend stores token in localStorage
4. Token is included in all subsequent API requests
5. Backend validates token and extracts user information
6. Access is granted based on user role

## 👥 User Roles

### Customer
- Access to dashboard
- Use all AI agents
- Manage leads and campaigns
- Monitor tasks

### Super Admin
- All customer permissions
- User management (CRUD)
- Toggle user roles and status
- System-wide monitoring
- View all users' data

## 🤖 Using AI Agents

### Example: Lead Enrichment

**API Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/agents/execute-sync" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "lead_enrichment",
    "input_data": {
      "email": "john@example.com",
      "company": "Example Corp"
    }
  }'
```

**Frontend Usage**:
```typescript
const result = await api.executeAgentSync('lead_enrichment', {
  email: 'john@example.com',
  company: 'Example Corp'
});
```

## 🔧 Configuration

### Required Environment Variables

```bash
# Application
APP_NAME=AI Agents Platform
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_agents_db

# Redis
REDIS_URL=redis://localhost:6379/0

# ChromaDB
CHROMA_PERSIST_DIRECTORY=./chroma_data

# OpenAI (optional)
OPENAI_API_KEY=your-openai-key

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-password

# External APIs (optional)
CLEARBIT_API_KEY=your-clearbit-key
HUNTER_API_KEY=your-hunter-key
```

## 📦 Database Models

- **User**: User accounts with authentication
- **Lead**: Sales leads with enrichment data
- **Campaign**: Marketing campaigns
- **Task**: Agent task executions

## 🧪 Testing

### Backend
```bash
pytest
```

### Frontend
```bash
cd frontend
npm test
```

## 🚀 Deployment

### Backend
1. Set production environment variables
2. Use a production WSGI server (Gunicorn)
3. Set up PostgreSQL and Redis
4. Configure reverse proxy (Nginx)

### Frontend
1. Build the application: `npm run build`
2. Deploy to Vercel, Netlify, or your hosting provider
3. Set `NEXT_PUBLIC_API_URL` to your backend URL

## 📝 License

This project is proprietary software.

## 🤝 Contributing

This is a private project. Contact the maintainers for contribution guidelines.

## 📧 Support

For support, please contact the development team.
