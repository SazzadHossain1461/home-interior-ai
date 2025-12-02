"use client";

import "../styles/globals.css";
import { AuthProvider, useAuth } from "../lib/authContext";
import { ToastProvider } from "../lib/toastContext";
import React, { useState } from "react";
import AuthModal from "../components/AuthModal";

function AppHeader() {
  const { user, logout } = useAuth();
  const [modalOpen, setModalOpen] = useState(false);
  return (
    <header className="w-full flex items-center justify-between py-5 px-8 bg-brand-white/95 backdrop-blur-sm border-b-2 border-brand-brown-200 shadow-soft sticky top-0 z-30">
      <span className="text-2xl font-bold tracking-tight text-brand-brown-800 font-serif">
        🏠 Home Interior AI
      </span>
      <div>
        {user ? (
          <div className="flex items-center gap-4">
            <span className="text-brand-brown-800 text-sm">{user.email}</span>
            <button
              className="bg-brand-brown-200 px-4 py-2 rounded-md hover:bg-brand-brown-300 text-brand-brown-800 font-semibold"
              onClick={logout}
            >
              Logout
            </button>
          </div>
        ) : (
          <button
            className="bg-brand-brown-800 text-brand-white px-5 py-2 rounded-md shadow-md hover:bg-brand-brown-900 font-semibold"
            onClick={() => setModalOpen(true)}
          >
            Sign in / Register
          </button>
        )}
      </div>
      <AuthModal isOpen={!user && modalOpen} onClose={() => setModalOpen(false)} />
    </header>
  );
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      <ToastProvider>
        <html lang="en">
          <body className="min-h-screen bg-gradient-to-br from-brand-light via-brand-cream to-brand-white">
            <AppHeader />
            <div className="min-h-screen">{children}</div>
          </body>
        </html>
      </ToastProvider>
    </AuthProvider>
  );
}
