# Testing Guide - Quick Start

This guide helps you quickly test all features of Home Interior AI.

## Pre-Flight Checks

### 1. Verify Setup

```bash
# From project root
python scripts/check_setup.py
```

This checks:
- Python version (3.10+)
- Backend dependencies
- ML dependencies (optional)
- Database configuration
- Required directories
- Environment file

### 2. Install Dependencies (if missing)

```bash
# Backend dependencies
cd backend
pip install -r requirements.txt

# ML dependencies (optional, for AI stylization)
pip install torch diffusers transformers accelerate datasets pillow

# Frontend dependencies
cd ../frontend
npm install
```

## Quick Test Sequence

### Step 1: Start Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Verify: Open http://localhost:8000/ - should see `{"msg": "Welcome to Home Interior AI API"}`

### Step 2: Start Frontend (new terminal)

```bash
cd frontend
npm run dev
```

Verify: Open http://localhost:3000 - should see the homepage

### Step 3: Automated API Tests

```bash
# Install test dependencies
pip install requests pillow

# Run tests
python tests/backend/test_api_endpoints.py
```

Expected output:
- ✓ Health check passed
- ✓ Registration successful
- ✓ Login successful
- ✓ Upload successful
- ✓ List designs works
- ✓ Recommendations endpoints work

**Note:** Stylization test may fail if ML dependencies not installed - that's okay!

### Step 4: Manual UI Tests

#### Test 1: User Authentication
1. Go to http://localhost:3000
2. Click "Sign in / Register"
3. Register: username `testuser`, email `test@example.com`, password `test123`
4. Login with same credentials
5. ✅ You should see your email in header

#### Test 2: Upload Image
1. Click "Choose File" and select any room photo
2. Fill in:
   - Title: "Test Room"
   - Description: "Testing upload"
   - Style: "minimal"
3. Click "Upload"
4. ✅ Success toast appears
5. ✅ Image shows in gallery below

#### Test 3: Edit Design
1. In gallery, click "Edit" on your design
2. Change title to "Updated Room"
3. Click "Save"
4. ✅ Changes appear immediately

#### Test 4: AI Stylization
**Note:** Requires ML dependencies. First time takes 1-2 minutes to download model.

1. Click "Stylize" button on a design
2. Wait (watch loading indicator)
3. ✅ AI result appears in gallery
4. ✅ Download button works

#### Test 5: Recommendations API

Open in browser or use curl:

```bash
# Trending styles
curl "http://localhost:8000/api/v1/recommendations/trending?limit=5"

# Search by style
curl "http://localhost:8000/api/v1/recommendations/search?style=minimal&limit=3"
```

✅ Should return JSON with style data

## Test Checklist

### Backend API ✅
- [ ] Health check: `GET /` returns 200
- [ ] Register user: `POST /api/v1/auth/register` creates user
- [ ] Login: `POST /api/v1/auth/login` sets cookie
- [ ] Upload image: `POST /api/v1/designs/upload` saves file
- [ ] List designs: `GET /api/v1/designs/list_uploaded` returns user's designs
- [ ] Stylize: `POST /api/v1/designs/{id}/stylize` generates AI result
- [ ] Recommendations: `GET /api/v1/recommendations/*` works

### Frontend UI ✅
- [ ] Homepage loads
- [ ] Register form works
- [ ] Login form works
- [ ] Upload form accepts files
- [ ] Gallery displays images
- [ ] Edit form updates design
- [ ] Delete removes design
- [ ] Stylize button triggers AI
- [ ] Toast notifications appear
- [ ] Download buttons work

## Common Issues & Fixes

### "Cannot connect to backend"
- ✅ Check backend is running: `curl http://localhost:8000/`
- ✅ Verify port 8000 not in use
- ✅ Check firewall settings

### "Stylization failed"
- ✅ Install ML deps: `pip install torch diffusers`
- ✅ Check server logs for error details
- ✅ Verify image file exists in `backend/uploads/`
- ✅ First run downloads model (~4GB) - wait for it

### "Database connection error"
- ✅ PostgreSQL running? `pg_isready`
- ✅ Check `.env` has correct DB credentials
- ✅ Database exists? `psql -U postgres -d homeinterior`

### "Module not found"
- ✅ Activate virtualenv: `source .venv/bin/activate` (Linux/Mac) or `.venv\Scripts\activate` (Windows)
- ✅ Install dependencies: `pip install -r backend/requirements.txt`

## Performance Expectations

| Operation | Expected Time |
|-----------|--------------|
| Upload | < 1 second |
| First model load | 30-60 seconds |
| Stylization (GPU) | 10-30 seconds |
| Stylization (CPU) | 1-2 minutes |
| Recommendations | 1-5 seconds |

## Next Steps After Testing

Once all tests pass:

1. **Integrate recommendations into frontend** - Add UI for trending styles
2. **Add async stylization** - Use Celery for background processing
3. **Fine-tune model** - Train on Pinterest dataset
4. **Add more features** - 2D/3D viewer, chat assistant, etc.

## Need Help?

- Check server logs for detailed errors
- See `docs/ML_INTEGRATION_GUIDE.md` for ML setup
- See `tests/README.md` for detailed test docs
- Review API docs at http://localhost:8000/docs

Happy testing! 🚀
