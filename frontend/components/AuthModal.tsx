"use client";

import React, { useState } from "react";
import { useAuth } from "../lib/authContext";

interface AuthModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const tabClass = (active: boolean) =>
  `px-6 py-3 focus:outline-none rounded-t-lg font-semibold transition-all ${active ? "bg-brand-brown-800 text-brand-white shadow-md" : "bg-brand-brown-50 text-brand-brown-600 hover:bg-brand-brown-100"}`;

export default function AuthModal({ isOpen, onClose }: AuthModalProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fields, setFields] = useState({ username: "", email: "", password: "" });
  const [successMsg, setSuccess] = useState<string | null>(null);
  const { login, register, loading, error } = useAuth();

  if (!isOpen) return null;
  const showEmail = mode === "register";

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    setFields({ ...fields, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (mode === "login") {
      const ok = await login(fields.username, fields.password);
      if (ok) onClose();
    } else {
      const ok = await register(fields.username, fields.email, fields.password);
      if (ok) {
        setSuccess("Registration successful! Please login.");
        setMode("login");
      }
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-brand-brown-900/60 backdrop-blur-sm">
      <div className="bg-brand-white rounded-xl shadow-warm p-8 w-full max-w-md relative border border-brand-brown-200">
        <button className="absolute top-4 right-4 text-brand-brown-400 hover:text-brand-brown-700 text-2xl font-bold w-8 h-8 flex items-center justify-center rounded-full hover:bg-brand-brown-50 transition-colors" onClick={onClose}>
          &times;
        </button>
        <h2 className="text-2xl font-bold text-brand-brown-900 mb-6 text-center">Welcome</h2>
        <div className="flex mb-6 border-b border-brand-brown-200">
          <button onClick={() => {setMode("login");setSuccess(null);}} className={tabClass(mode === "login")}>Login</button>
          <button onClick={() => {setMode("register");setSuccess(null);}} className={tabClass(mode === "register")}>Register</button>
        </div>
        {successMsg && <div className="bg-green-50 border border-green-200 text-green-800 px-4 py-3 mb-4 rounded-lg text-sm font-medium">{successMsg}</div>}
        <form className="flex flex-col gap-4" onSubmit={handleSubmit}>
          <label className="text-sm font-medium text-brand-brown-700">
            Username{showEmail ? " (pick a username)" : " or Email"}:
            <input name="username" type="text" className="input-field mt-1.5" value={fields.username} onChange={handleChange} required />
          </label>
          {showEmail && (
            <label className="text-sm font-medium text-brand-brown-700">
              Email:
              <input name="email" type="email" className="input-field mt-1.5" value={fields.email} onChange={handleChange} required />
            </label>
          )}
          <label className="text-sm font-medium text-brand-brown-700">
            Password:
            <input name="password" type="password" className="input-field mt-1.5" value={fields.password} onChange={handleChange} required />
          </label>
          {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-2 rounded-lg text-sm">{error}</div>}
          <button type="submit" className="btn-primary mt-2 disabled:opacity-60" disabled={loading}>
            {loading ? (mode === "login" ? "Logging in..." : "Registering...") : (mode === "login" ? "Login" : "Register")}
          </button>
        </form>
      </div>
    </div>
  );
}
