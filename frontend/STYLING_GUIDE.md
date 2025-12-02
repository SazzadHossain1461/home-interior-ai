# Bangladeshi Traditional Warm Styling Guide

This document describes the professional styling system using traditional Bangladeshi warm colors (white and brown combinations).

## Color Palette

### Primary Colors
- **Brand White**: `#fdfbf7` - Clean, warm white background
- **Brand Light**: `#fbfaf5` - Soft cream for gradients
- **Brand Cream**: `#f8f6f0` - Warm cream tone
- **Brand Beige**: `#f5f1eb` - Subtle beige accent

### Brown Scale (Traditional Warm Browns)
- **50**: `#f5f4f2` - Lightest brown (borders, subtle backgrounds)
- **100**: `#e7e4e0` - Very light brown
- **200**: `#d3cec7` - Light brown (borders, dividers)
- **300**: `#b9ada5` - Medium-light brown
- **400**: `#9f8c82` - Medium brown
- **500**: `#846b60` - Base brown
- **600**: `#69544d` - Dark brown
- **700**: `#503f3a` - Darker brown (text)
- **800**: `#372a27` - Very dark brown (primary buttons, headings)
- **900**: `#1e1514` - Darkest brown

### Accent Colors
- **Warm**: `#c97d5f` - Warm terracotta accent
- **Gold**: `#d4af6b` - Traditional gold accent

## Typography

- **Sans-serif**: Inter (body text, UI elements)
- **Serif**: Merriweather (headings, traditional feel)

## Component Classes

### Buttons
```tsx
// Primary button
className="btn-primary"
// Secondary button
className="btn-secondary"
```

### Input Fields
```tsx
className="input-field"
```

### Cards
```tsx
className="card"
```

## Usage Examples

### Background Gradients
```tsx
className="bg-gradient-to-br from-brand-light via-brand-cream to-brand-white"
```

### Text Colors
- Headings: `text-brand-brown-800` or `text-brand-brown-900`
- Body text: `text-brand-brown-700`
- Subtle text: `text-brand-brown-500`

### Borders
- Light borders: `border-brand-brown-100`
- Medium borders: `border-brand-brown-200`
- Strong borders: `border-brand-brown-300`

## Design Principles

1. **Warm & Inviting**: Uses warm browns and creams to create a cozy, traditional feel
2. **Professional**: Clean whites and structured layouts
3. **Bangladeshi Aesthetic**: Color palette inspired by traditional Bangladeshi design
4. **Accessible**: High contrast ratios for readability
5. **Modern**: Combines traditional colors with contemporary UI patterns

## Responsive Design

- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
- Flexible grid system with Tailwind CSS

## Shadows

- **Soft**: Subtle shadow for cards and elevated elements
- **Warm**: Slightly warmer shadow for modals and overlays

## Animations

- Smooth transitions (200ms)
- Hover effects with scale transforms
- Toast notifications with slide-in animations

