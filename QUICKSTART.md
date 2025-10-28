# Quick Start Guide

## 🚀 Get Up and Running in 5 Minutes

### Step 1: Backend Setup

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set up environment variables**:
```bash
# Copy the example file
cp .env.example .env

# Edit .env and set at minimum:
# - SECRET_KEY (any random string)
# - JWT_SECRET_KEY (any random string)
# - DATABASE_URL (PostgreSQL connection string)
```

3. **Start the backend**:
```bash
python main.py
```

Backend will be running at: http://localhost:8000
API Docs: http://localhost:8000/docs

### Step 2: Frontend Setup

1. **Navigate to frontend**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Start the frontend**:
```bash
npm run dev
```

Frontend will be running at: http://localhost:3000

### Step 3: Create Your First User

1. Open http://localhost:3000 in your browser
2. Click "Get Started" or "Sign Up"
3. Fill in the registration form
4. You'll be automatically logged in and redirected to the dashboard

### Step 4: Make Your First User a Super Admin

Since the first user is created as a regular customer, you need to manually promote them to super admin:

**Option 1: Using Python**
```python
from app.db.database import SessionLocal
from app.models.user import User

db = SessionLocal()
user = db.query(User).first()
user.is_superuser = True
db.commit()
print(f"User {user.username} is now a super admin!")
```

**Option 2: Using SQL**
```sql
UPDATE users SET is_superuser = true WHERE id = 1;
```

After this, logout and login again to access the admin dashboard at `/admin`.

### Step 5: Try an Agent

1. Go to "Agents" in the navigation
2. Click on "Lead Enrichment"
3. Enter an email address
4. Click "Execute"
5. View the results in "Tasks"

## 🎯 What's Next?

### Add Leads
- Navigate to "Leads"
- Click "Add Lead"
- Fill in the lead information
- Use "Enrich" to automatically fetch additional data

### Create a Campaign
- Navigate to "Campaigns"
- Click "Create Campaign"
- Fill in campaign details
- Start the campaign

### Monitor Tasks
- Navigate to "Tasks"
- View all agent executions
- Filter by status
- Cancel or delete tasks

### Admin Features (Super Admin only)
- Navigate to "Admin" dashboard
- Create new users
- Toggle user roles (Customer ↔ Super Admin)
- Activate/Deactivate users
- View system statistics

## 🔧 Troubleshooting

### Backend won't start
- Check if PostgreSQL is running
- Verify DATABASE_URL in .env
- Check if port 8000 is available

### Frontend won't start
- Check if Node.js 18+ is installed
- Delete node_modules and run `npm install` again
- Check if port 3000 is available

### Can't login
- Check if backend is running
- Open browser console for errors
- Verify API_URL in frontend/.env.local

### Agents not working
- Check if API keys are set (OPENAI_API_KEY, etc.)
- Some agents require external API keys
- Check backend logs for errors

## 📚 Learn More

- Full documentation: See README.md
- API documentation: http://localhost:8000/docs
- Frontend README: frontend/README.md

## 🆘 Need Help?

Check the logs:
- Backend: Console output where you ran `python main.py`
- Frontend: Browser console (F12)
- Database: Check PostgreSQL logs

Common issues are usually:
1. Missing environment variables
2. Database connection problems
3. Port conflicts
4. Missing API keys for external services
