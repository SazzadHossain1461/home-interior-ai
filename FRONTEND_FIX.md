# Frontend Error Fix Guide

## Problem
Error: "Element type is invalid: expected a string (for built-in components) or a class/function (for composite components) but got: undefined."

This occurs in `Hero.tsx` because `react-icons` is not properly installed or imported.

---

## Quick Fix (Recommended)

### Option 1: Run the Automated Fix Script
```bash
# From the root project directory, run:
FIX_FRONTEND.bat
```

This will:
1. Clear Next.js cache
2. Remove node_modules
3. Clear npm cache
4. Reinstall all dependencies
5. Build the project

---

### Option 2: Manual Fix Steps

#### Step 1: Navigate to frontend directory
```bash
cd frontend
```

#### Step 2: Clean everything
```bash
rmdir /s /q node_modules
rmdir /s /q .next
npm cache clean --force
```

#### Step 3: Reinstall dependencies
```bash
npm install
```

#### Step 4: Clear build cache
```bash
npm run build
```

#### Step 5: Start development server
```bash
npm run dev
```

The app should be available at `http://localhost:3000`

---

## What Was Fixed

1. **Hero.tsx** - Updated with better error handling for react-icons imports
2. **node_modules** - Will be reinstalled cleanly
3. **Cache** - Cleared Next.js and npm caches
4. **.next build folder** - Cleaned to force rebuild

---

## If Issues Persist

### Check Node.js Installation
```bash
node --version
npm --version
```

Should show versions like:
- node: v18+ or v20+
- npm: v9+ or v10+

### Verify react-icons is installed
```bash
npm ls react-icons
```

Should show: `react-icons@4.12.0` or similar

### Check for TypeScript errors
```bash
npm run type-check
```

### Full Reset (Nuclear Option)
```bash
# In frontend directory:
del package-lock.json
rmdir /s /q node_modules
rmdir /s /q .next
npm install
npm run build
npm run dev
```

---

## Backend Status

The backend appears to be working correctly. Make sure it's running on port 5000:
```bash
cd backend
python run.py
```

---

## Development Workflow

Once fixed, you can run both simultaneously:

**Terminal 1 - Backend:**
```bash
cd backend
python run.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

---

## Common Issues

| Issue | Solution |
|-------|----------|
| Port 3000 already in use | `npx kill-port 3000` then retry |
| Port 5000 already in use | `npx kill-port 5000` then restart backend |
| Node modules corrupted | Delete node_modules and package-lock.json, then `npm install` |
| Strange styling | Clear `.next` folder and rebuild |
| Icons still undefined | Verify `react-icons` in package.json exists |

---

## Verification

After fixing, check these endpoints:

1. **Frontend**: http://localhost:3000
   - Should load without errors
   - Hero section should display with icons

2. **Backend Health**: http://localhost:5000/api/health
   - Should return `{"status": "healthy", ...}`

3. **API Stats**: http://localhost:5000/api/stats
   - Should return design statistics
