// i18n configuration
export const supportedLanguages = {
  en: 'English',
  bn: 'বাংলা',
}

export const defaultLanguage = 'en'

export const translations = {
  en: {
    navigation: {
      home: 'Home',
      designs: 'My Designs',
      about: 'About Us',
      contact: 'Contact',
      features: 'Features',
      gallery: 'Gallery',
    },
    hero: {
      title: 'Modern Living with Traditional Aesthetics',
      subtitle: 'Transform your space with AI-powered design',
      description: 'Upload your room photo and get AI-generated interior design suggestions tailored to your preferences.',
      cta: 'Start Designing',
    },
    design: {
      title: 'Create Your Perfect Design',
      subtitle: 'Upload your room and let AI generate beautiful designs',
      uploadLabel: 'Upload Room Image',
      roomType: 'Room Type',
      style: 'Design Style',
      colorScheme: 'Color Scheme',
      generate: 'Generate Design',
      generating: 'Generating Design...',
    },
    features: {
      title: 'Powered by Advanced AI',
      subtitle: 'Our platform uses cutting-edge machine learning',
    },
    gallery: {
      title: 'Design Gallery',
      subtitle: 'Explore beautiful interior designs',
    },
  },
  bn: {
    navigation: {
      home: 'হোম',
      designs: 'আমার ডিজাইন',
      about: 'আমাদের সম্পর্কে',
      contact: 'যোগাযোগ',
      features: 'বৈশিষ্ট্য',
      gallery: 'গ্যালারি',
    },
    hero: {
      title: 'ঐতিহ্যবাহী নান্দনিকতার সাথে আধুনিক জীবনযাপন',
      subtitle: 'AI-চালিত ডিজাইন দিয়ে আপনার স্থান রূপান্তরিত করুন',
      description: 'আপনার ঘরের ছবি আপলোড করুন এবং AI-এর সাহায্যে ডিজাইন পরামর্শ পান।',
      cta: 'ডিজাইন শুরু করুন',
    },
    design: {
      title: 'আপনার নিখুঁত ডিজাইন তৈরি করুন',
      subtitle: 'আপনার ঘর আপলোড করুন এবং AI সুন্দর ডিজাইন তৈরি করতে দিন',
      uploadLabel: 'ঘরের ছবি আপলোড করুন',
      roomType: 'ঘরের ধরন',
      style: 'ডিজাইনের স্টাইল',
      colorScheme: 'রঙের স্কিম',
      generate: 'ডিজাইন তৈরি করুন',
      generating: 'ডিজাইন তৈরি করছি...',
    },
    features: {
      title: 'উন্নত AI দ্বারা চালিত',
      subtitle: 'আমাদের প্ল্যাটফর্ম অত্যাধুনিক মেশিন লার্নিং ব্যবহার করে',
    },
    gallery: {
      title: 'ডিজাইন গ্যালারি',
      subtitle: 'সুন্দর অভ্যন্তরীণ ডিজাইন অন্বেষণ করুন',
    },
  },
}

export const getTranslation = (lang: keyof typeof translations, key: string): string => {
  const keys = key.split('.')
  let value: any = translations[lang]
  
  for (const k of keys) {
    if (value && typeof value === 'object' && k in value) {
      value = value[k]
    } else {
      return key
    }
  }
  
  return typeof value === 'string' ? value : key
}
