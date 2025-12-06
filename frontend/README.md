# Home Interior AI - Frontend

## Setup Instructions

### Prerequisites
- Node.js 16+
- npm or yarn

### Installation

1. Navigate to frontend directory
```bash
cd frontend
```

2. Install dependencies
```bash
npm install
```

3. Configure environment
```bash
# Edit .env.local
NEXT_PUBLIC_API_URL=http://localhost:5000
```

4. Start development server
```bash
npm run dev
```

5. Open in browser
```
http://localhost:3000
```

## Build & Deployment

### Development
```bash
npm run dev
```

### Production Build
```bash
npm run build
npm start
```

### Type Checking
```bash
npm run type-check
```

### Linting
```bash
npm run lint
```

## Project Structure

```
frontend/
├── app/
│   ├── layout.tsx          # Root layout
│   ├── page.tsx            # Home page
│   └── globals.css         # Global styles
├── components/
│   ├── Navbar.tsx          # Navigation
│   ├── Hero.tsx            # Hero section
│   ├── DesignGenerator.tsx  # Main generator
│   ├── Features.tsx        # Features section
│   ├── Gallery.tsx         # Design gallery
│   └── Footer.tsx          # Footer
├── public/                 # Static assets
├── package.json            # Dependencies
├── next.config.mjs         # Next.js config
├── tailwind.config.ts      # Tailwind config
├── tsconfig.json           # TypeScript config
└── postcss.config.mjs      # PostCSS config
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Type checking with TypeScript

## Technology Stack

### Frontend Framework
- Next.js 14.0.4
- React 18.2.0
- TypeScript 5.3.2

### Styling
- Tailwind CSS 3.3.6
- PostCSS 8.4.31

### Libraries
- axios - HTTP client
- framer-motion - Animations
- zustand - State management
- react-hot-toast - Notifications
- react-icons - Icon library

## Features

- ✅ AI-powered interior design generation
- ✅ SimCLR feature extraction
- ✅ Multiple design styles and color schemes
- ✅ Responsive design (mobile, tablet, desktop)
- ✅ Real-time design preview
- ✅ Download generated designs
- ✅ Design gallery
- ✅ Smooth animations
- ✅ Modern UI/UX

## API Integration

The frontend communicates with the backend API at:
```
http://localhost:5000/api
```

### Main Endpoints
- `POST /api/upload` - Generate design
- `GET /api/room-types` - Available room types
- `GET /api/styles` - Available styles
- `GET /api/color-schemes` - Available color schemes
- `GET /api/health` - Health check

## Performance

- Optimized images
- Code splitting
- Lazy loading components
- CSS minification
- JavaScript minification

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Troubleshooting

### Port Already in Use
```bash
PORT=3001 npm run dev
```

### CORS Issues
Make sure backend is running and CORS is enabled:
```bash
# Backend must be running on port 5000
python run.py
```

### Module Not Found
```bash
rm -rf node_modules
npm install
```

## Contributing

1. Create feature branch
2. Make changes
3. Run type-check and lint
4. Submit pull request

## License

MIT

## Support

For issues or questions:
1. Check documentation
2. Review API docs
3. Create GitHub issue

---

Made with ❤️ for Home Interior Design
