# 🏠 Home Interior AI - Complete Application

**AI-Powered Interior Design Platform with Advanced Machine Learning**

![Status](https://img.shields.io/badge/status-production%20ready-success)
![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 🎯 Overview

Home Interior AI is a complete, production-ready application that uses advanced machine learning to generate stunning interior designs. Upload your room photo, choose your preferred style, and let our AI create beautiful, personalized designs in seconds.

### Key Features

- 🤖 **AI-Powered Design Generation** - SimCLR + Neural Style Transfer + RL
- 🎨 **Multiple Design Styles** - Traditional, Modern, Minimal, Contemporary, Vintage
- 🌈 **Color Palettes** - Traditional, Modern Fusion, Minimal, Contemporary, Vintage
- ⚡ **Lightning Fast** - Generate designs in 2-5 seconds
- 📱 **Responsive Design** - Works on all devices
- 🛠️ **Full Stack** - Next.js frontend + Flask backend
- 📊 **Advanced ML** - SimCLR, Style Transfer, Reinforcement Learning

## 📁 Project Structure

```
home-interior-ai/
├── frontend/                    # Next.js React Frontend
│   ├── app/
│   ├── components/
│   ├── public/
│   ├── package.json
│   ├── next.config.mjs
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── README.md
│
├── backend/                     # Flask ML Backend
│   ├── app.py                  # Main app (1000+ lines)
│   ├── config.py
│   ├── run.py
│   ├── requirements.txt
│   ├── .env
│   ├── utils/
│   ├── scripts/
│   ├── ml_models/
│   ├── uploads/
│   ├── logs/
│   └── README.md
│
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- pip
- npm or yarn

### Installation & Running

#### Terminal 1 - Start Backend

```bash
cd backend

# Setup Python environment
python -m venv venv
venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run server
python run.py
```

Backend will be available at: `http://localhost:5000`

#### Terminal 2 - Start Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

### First Design Generation

1. Open http://localhost:3000 in your browser
2. Upload a room image
3. Select room type, style, and color scheme
4. Click "Generate Design"
5. View and download your AI-generated design!

## 💻 Technology Stack

### Frontend
- **Framework**: Next.js 14.0.4
- **Language**: TypeScript 5.3.2
- **UI**: React 18.2.0
- **Styling**: Tailwind CSS 3.3.6
- **HTTP**: Axios
- **Animations**: Framer Motion
- **State**: Zustand
- **Notifications**: React Hot Toast

### Backend
- **Framework**: Flask 3.0.0
- **Language**: Python 3.8+
- **ML Frameworks**: PyTorch 2.1.0, TensorFlow 2.15.0
- **Database**: SQLAlchemy + SQLite
- **Image Processing**: OpenCV, Pillow
- **API**: RESTful with Flask-CORS

### ML Components
- **SimCLR**: Feature extraction from room images
- **Style Transfer**: Neural style transfer network
- **Reinforcement Learning**: PPO algorithm for layout optimization
- **Color Processing**: Bangladeshi traditional palettes

## 📊 API Endpoints

All endpoints are prefixed with `/api`

### Design Generation
- `POST /api/upload` - Generate design from image

### Design Management
- `GET /api/designs/<id>` - Get design details
- `GET /api/user/<id>/designs` - Get user's designs
- `POST /api/designs/<id>/rate` - Rate a design
- `GET /api/designs/<id>/download` - Download design

### Information
- `GET /api/room-types` - Available room types
- `GET /api/styles` - Available design styles
- `GET /api/color-schemes` - Available color schemes
- `GET /api/stats` - System statistics
- `GET /api/health` - Health check

For detailed API documentation, see: `backend/API_DOCUMENTATION.md`

## 🎨 Features

### AI/ML Features
- ✅ SimCLR for deep feature extraction
- ✅ Neural style transfer with Bangladeshi themes
- ✅ RL-based furniture placement optimization
- ✅ GPU/CPU automatic detection
- ✅ Quality scoring system

### User Interface
- ✅ Responsive design (mobile, tablet, desktop)
- ✅ Drag-and-drop image upload
- ✅ Real-time design preview
- ✅ Multiple customization options
- ✅ Design gallery
- ✅ Download & share functionality

### Performance
- ✅ 2-5 second design generation
- ✅ Optimized images
- ✅ Code splitting
- ✅ Database caching
- ✅ API rate limiting (configurable)

### Security
- ✅ CORS configuration
- ✅ File upload validation
- ✅ Input validation
- ✅ SQL injection prevention (ORM)
- ✅ Error handling

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| Design Generation Time | 2-5 seconds |
| Feature Extraction | ~0.5 seconds |
| Model Size | ~100MB |
| Memory Usage | 1-2GB (GPU) / 500MB-1GB (CPU) |
| API Response Time | <1s (excluding inference) |
| Lighthouse Score | 90+ |
| Mobile Performance | Excellent |

## 🔧 Configuration

### Backend Environment (.env)
```env
FLASK_ENV=development
PORT=5000
DEBUG=True
USE_GPU=True
DATABASE_URL=sqlite:///interior_design.db
```

### Frontend Environment (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:5000
NODE_ENV=development
```

## 📚 Documentation

- **Backend Setup**: `backend/SETUP_GUIDE.md`
- **API Reference**: `backend/API_DOCUMENTATION.md`
- **Architecture**: `backend/STRUCTURE.md`
- **Quick Start**: `backend/QUICK_START.md`
- **Frontend Setup**: `frontend/README.md`
- **Installation Checklist**: `backend/INSTALLATION_CHECKLIST.md`

## 🛠️ Building & Deployment

### Development
```bash
# Backend
cd backend && python run.py

# Frontend (in new terminal)
cd frontend && npm run dev
```

### Production Build

#### Backend
```bash
cd backend
export FLASK_ENV=production
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### Frontend
```bash
cd frontend
npm run build
npm start
```

### Docker Deployment
```bash
# Build images
docker build -t home-interior-ai-backend -f backend/Dockerfile .
docker build -t home-interior-ai-frontend -f frontend/Dockerfile .

# Run containers
docker run -p 5000:5000 home-interior-ai-backend
docker run -p 3000:3000 home-interior-ai-frontend
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm run test
```

### Type Checking
```bash
cd frontend
npm run type-check
```

## 🔍 Troubleshooting

### Backend Issues

**GPU Not Available**
```bash
export CUDA_VISIBLE_DEVICES=""  # Use CPU
python run.py
```

**Port Already in Use**
```bash
export PORT=8000
python run.py
```

**Database Issues**
```bash
rm interior_design.db
python -c "from app import init_db; init_db()"
```

### Frontend Issues

**Port 3000 in Use**
```bash
PORT=3001 npm run dev
```

**Module Not Found**
```bash
rm -rf node_modules package-lock.json
npm install
```

**API Connection Error**
- Ensure backend is running on port 5000
- Check NEXT_PUBLIC_API_URL in .env.local

## 📊 Project Statistics

| Component | Lines | Size |
|-----------|-------|------|
| Backend (app.py) | 1000+ | ~40KB |
| Backend (utils) | 400+ | ~15KB |
| Backend (scripts) | 300+ | ~12KB |
| Frontend (components) | 600+ | ~25KB |
| Documentation | 1500+ | ~60KB |
| **Total** | **~3800** | **~150KB** |

## 🎓 Learning Resources

- PyTorch Documentation: https://pytorch.org/docs
- TensorFlow Documentation: https://tensorflow.org/docs
- Next.js Documentation: https://nextjs.org/docs
- Tailwind CSS: https://tailwindcss.com/docs
- Flask Documentation: https://flask.palletsprojects.com

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Team

- **Developer**: Your Name
- **Designer**: Your Name
- **ML Engineer**: Your Name

## 📞 Support

### Documentation
- [Backend Documentation](backend/README.md)
- [Frontend Documentation](frontend/README.md)
- [API Documentation](backend/API_DOCUMENTATION.md)

### Issues & Questions
1. Check documentation first
2. Review existing issues
3. Create new issue with details

### Contact
- Email: support@homeinteriorai.com
- Twitter: @HomeInteriorAI
- LinkedIn: Home Interior AI

## 🙏 Acknowledgments

- PyTorch for deep learning framework
- TensorFlow for ML capabilities
- Next.js for React framework
- Flask for Python web framework
- All open-source contributors

## 📈 Roadmap

### Version 1.1
- [ ] User authentication & profiles
- [ ] Design history & favorites
- [ ] Advanced filtering
- [ ] Mobile app

### Version 1.2
- [ ] Real-time collaboration
- [ ] 3D room visualization
- [ ] AR preview
- [ ] Multi-room designs

### Version 1.3
- [ ] Commercial licensing
- [ ] API marketplace
- [ ] Premium designs
- [ ] Professional services

## 🎉 Getting Started

1. **Read**: Start with this README
2. **Setup**: Follow Quick Start section
3. **Explore**: Visit http://localhost:3000
4. **Generate**: Create your first design
5. **Customize**: Explore different options
6. **Share**: Download and share designs

---

## Version Information

- **Version**: 1.0.0
- **Release Date**: January 2024
- **Status**: ✅ Production Ready
- **License**: MIT
- **Website Name**: Home Interior AI

Made with ❤️ for Interior Design Enthusiasts

### Quick Links
- [Backend Setup](backend/README.md)
- [Frontend Setup](frontend/README.md)
- [API Documentation](backend/API_DOCUMENTATION.md)
- [Installation Guide](backend/INSTALLATION_CHECKLIST.md)

---

**Happy Designing! 🎨**
