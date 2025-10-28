# AI Agents Platform - Frontend

A modern Next.js frontend application for the AI Agents Platform with separate customer and super admin interfaces.

## Features

### Customer Features
- **Dashboard**: Overview of tasks, agents, and recent activity
- **Agents**: Access to all AI agents (Lead Enrichment, Data Collection, Data Cleaning, Email Marketing, Content Generation)
- **Leads Management**: Create, view, update, and enrich leads
- **Campaigns**: Create and manage marketing campaigns
- **Tasks**: Monitor agent task executions in real-time

### Super Admin Features
- All customer features plus:
- **User Management**: Create, edit, delete users
- **Role Management**: Toggle superuser and active status
- **System Monitoring**: View system-wide statistics
- **Agent Overview**: Monitor all available agents

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Form Handling**: React Hook Form
- **Date Formatting**: date-fns

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create `.env.local` file:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Project Structure

```
frontend/
├── app/                    # Next.js app directory
│   ├── login/             # Login page
│   ├── register/          # Registration page
│   ├── dashboard/         # Customer dashboard
│   ├── admin/             # Super admin dashboard
│   ├── agents/            # Agents pages
│   ├── leads/             # Leads management
│   ├── campaigns/         # Campaigns management
│   └── tasks/             # Tasks monitoring
├── components/            # React components
│   ├── ui/               # UI components (Button, Input, Card)
│   ├── dashboard/        # Dashboard components
│   └── ...
├── lib/                  # Utilities
│   ├── api.ts           # API client
│   └── auth.ts          # Authentication utilities
└── public/              # Static assets
```

## Authentication

The application uses JWT-based authentication:

1. Users register or login
2. JWT token is stored in localStorage
3. Token is automatically included in API requests
4. Users are redirected based on their role:
   - Super Admin → `/admin`
   - Customer → `/dashboard`

## Role-Based Access

- **Customer**: Can access all agent features, manage their own leads, campaigns, and tasks
- **Super Admin**: Has all customer permissions plus user management and system monitoring

## API Integration

The frontend communicates with the backend API through the `api.ts` client:

- Automatic token injection
- Error handling and 401 redirects
- Type-safe API calls

## Building for Production

```bash
npm run build
npm start
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

## Environment Variables

- `NEXT_PUBLIC_API_URL` - Backend API URL (default: http://localhost:8000)
