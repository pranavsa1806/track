# Railway Track Fittings Inspection System - Frontend

Modern Next.js frontend for the AI-enabled Railway Track Inspection System.

## Tech Stack

- **Next.js 16** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Radix UI** - Component library

## Setup

1. **Install dependencies:**
```bash
npm install
# or
pnpm install
```

2. **Run development server:**
```bash
npm run dev
# or
pnpm dev
```

3. **Open browser:**
   - http://localhost:3000

## Features

- 🔐 Employee login system
- 📱 QR code scanning interface
- 📋 Item details and inspection history
- ✏️ Inspection form with image upload
- 📊 Real-time dashboard with analytics
- 📦 Inventory management

## API Configuration

The frontend connects to the backend API at `http://localhost:8000`. Update `API_BASE` in component files if your backend runs on a different port.

## Project Structure

```
app/
  ├── page.tsx          # Main app router
  ├── layout.tsx        # Root layout
  └── globals.css       # Global styles

components/
  ├── pages/            # Page components
  │   ├── LoginPage.tsx
  │   ├── QrScanPage.tsx
  │   ├── ItemDetailsPage.tsx
  │   ├── InspectionFormPage.tsx
  │   ├── DashboardPage.tsx
  │   └── InventoryPage.tsx
  └── shared/           # Shared components
```
