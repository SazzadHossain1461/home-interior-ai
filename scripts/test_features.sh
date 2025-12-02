#!/bin/bash
# Quick test script for Home Interior AI features
# Run this to verify everything is working

echo "========================================="
echo "Home Interior AI - Feature Test Script"
echo "========================================="

# Check if backend is running
echo -n "Checking backend server... "
if curl -s http://localhost:8000/ > /dev/null; then
    echo "✓ Running"
else
    echo "✗ Not running"
    echo "  Start with: cd backend && uvicorn app.main:app --reload"
    exit 1
fi

# Check if frontend is running
echo -n "Checking frontend server... "
if curl -s http://localhost:3000 > /dev/null; then
    echo "✓ Running"
else
    echo "✗ Not running"
    echo "  Start with: cd frontend && npm run dev"
fi

# Test health endpoint
echo -n "Testing health endpoint... "
RESPONSE=$(curl -s http://localhost:8000/)
if echo "$RESPONSE" | grep -q "Welcome"; then
    echo "✓ OK"
else
    echo "✗ Failed"
fi

# Test auth endpoint exists
echo -n "Testing auth endpoints... "
if curl -s http://localhost:8000/api/v1/auth/login -X POST > /dev/null; then
    echo "✓ Endpoints exist"
else
    echo "✗ Failed"
fi

# Test recommendations endpoint
echo -n "Testing recommendations... "
RESPONSE=$(curl -s "http://localhost:8000/api/v1/recommendations/trending?limit=1")
if echo "$RESPONSE" | grep -q "trending"; then
    echo "✓ OK"
else
    echo "✗ Failed (may need datasets package)"
fi

echo ""
echo "========================================="
echo "Basic checks complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Open http://localhost:3000 in browser"
echo "2. Register a new account"
echo "3. Upload a test image"
echo "4. Try the 'Stylize' feature"
echo ""
echo "For detailed testing, see tests/README.md"

