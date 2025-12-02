# Testing Guide

This guide explains how to test all features of Home Interior AI.

## Prerequisites

1. **Backend running:**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

2. **Frontend running:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Database:**
   - PostgreSQL should be running
   - Database `homeinterior` should exist
   - Tables will be created automatically on first run

## Quick Test Checklist

### 1. Authentication ✅
- [ ] Register a new user
- [ ] Login with credentials
- [ ] Check that JWT cookie is set
- [ ] Verify `/api/v1/auth/me` returns user info

### 2. Image Upload ✅
- [ ] Upload a room photo (single file)
- [ ] Upload multiple images at once
- [ ] Verify validation (file type, size)
- [ ] Check that images appear in gallery

### 3. Gallery & CRUD ✅
- [ ] View all uploaded designs
- [ ] Edit design title/description/style
- [ ] Delete a design
- [ ] Verify images are removed from disk

### 4. ML Stylization ✅
- [ ] Click "Stylize" on a design
- [ ] Wait for AI processing (may take 30-60 seconds first time)
- [ ] Verify AI result appears in gallery
- [ ] Download original and AI images

### 5. Recommendations ✅
- [ ] Test `/api/v1/recommendations/search?style=minimal`
- [ ] Test `/api/v1/recommendations/trending`
- [ ] Test `/api/v1/recommendations/inspirations`
- [ ] Verify Pinterest dataset is loading

## Automated Testing

### Backend API Tests

```bash
# Install test dependencies
pip install requests pillow

# Run automated tests
python tests/backend/test_api_endpoints.py
```

This will test:
- Health check
- User registration/login
- Image upload
- Design listing
- Stylization (if ML deps installed)
- Recommendations endpoints

## Manual Testing Steps

### Test 1: User Registration & Login

1. Open browser to `http://localhost:3000`
2. Click "Sign in / Register"
3. Fill in registration form:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `testpass123`
4. Click "Register"
5. Switch to "Login" tab
6. Login with same credentials
7. Verify you're logged in (email shows in header)

### Test 2: Upload & Gallery

1. While logged in, scroll to upload section
2. Click "Choose File" and select a room photo
3. Fill in:
   - Title: "My Living Room"
   - Description: "Cozy modern space"
   - Style: "minimal"
4. Click "Upload"
5. Verify:
   - Success toast appears
   - Image appears in gallery below
   - All metadata shows correctly

### Test 3: Edit & Delete

1. In gallery, click "Edit" on a design
2. Change title to "Updated Title"
3. Click "Save"
4. Verify changes appear
5. Click "Delete"
6. Confirm deletion
7. Verify design is removed

### Test 4: AI Stylization

**Note:** Requires ML dependencies. First time may take 1-2 minutes to download model.

1. Upload a design (if you haven't already)
2. Click "Stylize" button
3. Wait for processing (watch loading indicator)
4. Verify:
   - Loading overlay appears
   - Success toast shows
   - AI result image appears in gallery
   - Download button works for AI image

### Test 5: Recommendations API

Open browser or use curl:

```bash
# Search by style
curl "http://localhost:8000/api/v1/recommendations/search?style=minimal&limit=5"

# Get trending styles
curl "http://localhost:8000/api/v1/recommendations/trending?limit=10"

# Get random inspirations
curl "http://localhost:8000/api/v1/recommendations/inspirations?limit=3"
```

## Expected Behavior

### Successful Upload
- ✅ File validated (type, size)
- ✅ Image saved to `backend/uploads/`
- ✅ Database record created
- ✅ Gallery updates immediately
- ✅ Success toast notification

### Successful Stylization
- ✅ Design found and authenticated
- ✅ Original image loaded
- ✅ Stable Diffusion model loads (first time only)
- ✅ AI generation runs (30-60 seconds)
- ✅ Result saved to `backend/uploads/ai_*.jpg`
- ✅ Database updated with `ai_result_url`
- ✅ Gallery refreshes with AI image
- ✅ Success toast notification

### Successful Recommendations
- ✅ Pinterest dataset loads (first time downloads)
- ✅ Search returns matching results
- ✅ Trending styles extracted
- ✅ Random inspirations generated

## Troubleshooting

### "Stylization failed"
- Check if `torch` and `diffusers` are installed: `pip list | grep -E "torch|diffusers"`
- Check server logs for detailed error
- Verify image file exists in uploads folder
- Try CPU mode if GPU unavailable

### "Cannot connect to backend"
- Ensure backend is running: `curl http://localhost:8000/`
- Check port 8000 is not in use
- Verify CORS settings if calling from different origin

### "Recommendations not loading"
- First load downloads dataset from Hugging Face (may take time)
- Check internet connection
- Verify `datasets` package installed: `pip install datasets`

### Database errors
- Ensure PostgreSQL is running
- Verify connection string in `.env`
- Check tables exist: `psql -U postgres -d homeinterior -c "\dt"`

## Performance Expectations

- **Upload:** < 1 second
- **First model load:** 30-60 seconds (downloads ~4GB)
- **Subsequent stylization:** 10-30 seconds (GPU) or 1-2 minutes (CPU)
- **Recommendations:** 1-5 seconds (first load slower)

## Next Steps

After basic tests pass:
1. Test with different image sizes
2. Test edge cases (empty files, invalid formats)
3. Test concurrent requests
4. Test with fine-tuned models
5. Integrate recommendations into frontend UI
