"use client";

import FileUpload from "../components/FileUpload";
import React, { useEffect, useState } from "react";
import { useAuth } from "../lib/authContext";
import { useToast } from "../lib/toastContext";

interface Design {
  id: number;
  title?: string | null;
  description?: string | null;
  style?: string | null;
  image_url: string;
  ai_result_url?: string | null;
  created_at: string;
}

function downloadUrl(url: string, filename: string) {
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => a.remove(), 100);
}

function Gallery({ designs, onRefresh }:
  { designs: Design[], onRefresh: () => void }) {
  const [editId, setEditId] = useState<number|null>(null);
  const [editVals, setEditVals] = useState<{title?: string; description?: string; style?: string}>({});
  const [loading, setLoading] = useState(0);
  const [err, setErr] = useState<string | null>(null);
  const { showToast } = useToast();

  async function handleDelete(id: number) {
    if (!window.confirm("Really delete this design?")) return;
    setLoading(id);
    setErr(null);
    const resp = await fetch(`http://localhost:8000/api/v1/designs/${id}`, {
      method: "DELETE",
      credentials: "include",
    });
    setLoading(0);
    if (resp.ok) {
      showToast("Design deleted!", "success");
      onRefresh();
    } else {
      showToast("Delete failed", "error");
    }
  }

  function startEdit(d: Design) {
    setEditId(d.id);
    setEditVals({ title: d.title || "", description: d.description || "", style: d.style || "uploaded" });
  }
  function cancelEdit() { setEditId(null); setEditVals({}); }

  async function handleEditSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!editId) return;
    setLoading(editId);
    setErr(null);
    const fd = new FormData();
    fd.append("title", editVals.title || "");
    fd.append("description", editVals.description || "");
    fd.append("style", editVals.style || "uploaded");
    const res = await fetch(`http://localhost:8000/api/v1/designs/${editId}`, {
      method: "PUT",
      body: fd,
      credentials: "include",
    });
    setLoading(0);
    setEditId(null);
    setEditVals({});
    if (res.ok) {
      showToast("Design updated!", "success");
      onRefresh();
    } else {
      setErr("Edit failed");
      showToast("Edit failed", "error");
    }
  }

  async function handleStylize(id: number) {
    setLoading(id);
    setErr(null);
    const res = await fetch(`http://localhost:8000/api/v1/designs/${id}/stylize`, {
      method: "POST",
      credentials: "include",
    });
    setLoading(0);
    if (res.ok) {
      showToast("Stylization complete!", "success");
      onRefresh();
    } else {
      setErr("Stylize failed");
      showToast("Stylize failed", "error");
    }
  }

  if (designs.length === 0) return null;
  return (
    <div className="mt-12 w-full max-w-4xl mx-auto">
      <h2 className="text-3xl font-bold mb-6 text-center text-brand-brown-800">Uploaded Designs Gallery</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 p-4">
        {designs.map((d, i) => (
          <div key={d.id} className="flex flex-col gap-4 border border-brand-brown-100 rounded-lg p-4 bg-brand-white shadow-lg relative transition-transform transform hover:scale-105">
            <img src={`http://localhost:8000/uploads/${d.image_url}`} alt={d.title || `Uploaded ${i+1}`} className="h-48 w-full object-contain rounded-md border border-brand-brown-100 bg-brand-brown-50" />
            <div className="flex-1 flex flex-col justify-between">
              {editId === d.id ? (
                <form className="flex flex-col gap-2" onSubmit={handleEditSubmit}>
                  <input className="border border-brand-brown-200 rounded-md px-3 py-2 text-sm" type="text" value={editVals.title} onChange={e=>setEditVals(v=>({...v,title:e.target.value}))} maxLength={80} />
                  <input className="border border-brand-brown-200 rounded-md px-3 py-2 text-sm" type="text" value={editVals.description} onChange={e=>setEditVals(v=>({...v,description:e.target.value}))} maxLength={180} />
                  <select className="border border-brand-brown-200 rounded-md px-3 py-2 text-sm" value={editVals.style} onChange={e=>setEditVals(v=>({...v,style:e.target.value}))}>
                    {["uploaded","traditional","minimal","cyberpunk","scandi"].map(s=><option key={s}>{s}</option>)}
                  </select>
                  <div className="flex gap-2 mt-2">
                    <button className="bg-brand-brown-700 text-white px-4 py-2 rounded-md text-sm font-semibold" disabled={loading===d.id}>Save</button>
                    <button type="button" className="px-4 py-2 bg-brand-brown-100 rounded-md text-sm font-semibold" onClick={cancelEdit} disabled={loading===d.id}>Cancel</button>
                  </div>
                  {err && <div className="text-xs text-red-600 mt-1">{err}</div>}
                </form>
              ) : (
                <>
                {d.title && <div className="font-bold text-lg text-brand-brown-900">{d.title}</div>}
                {d.description && <div className="text-sm text-brand-brown-700 mt-1">{d.description}</div>}
                <div className="flex flex-wrap gap-2 mt-3 text-xs">
                  <span className="px-2 py-1 bg-brand-brown-50 rounded-full border border-brand-brown-200 text-brand-brown-800">Style: {d.style}</span>
                  <span className="px-2 py-1 text-brand-brown-500">{new Date(d.created_at).toLocaleString()}</span>
                </div>
                </>
              )}
              {d.ai_result_url && (
                <div className="mt-3 flex items-center gap-3">
                  <span className="font-semibold text-sm">AI Result:</span>
                  <img src={`http://localhost:8000/uploads/${d.ai_result_url}`} alt="AI Result" className="h-20 w-20 object-contain border rounded-md" />
                  <button className="ml-auto text-xs bg-brand-brown-200 text-brand-brown-900 px-3 py-1 rounded-md font-semibold" onClick={()=>downloadUrl(`http://localhost:8000/uploads/${d.ai_result_url}`, d.ai_result_url || "ai-design.png")}>Download</button>
                </div>
              )}
            </div>
            <div className="flex flex-col gap-2 absolute right-3 top-3">
              {editId !== d.id && (
                <>
                <button className="text-xs px-3 py-1 bg-brand-brown-100 rounded-md hover:bg-brand-brown-200" onClick={()=>startEdit(d)} disabled={loading===d.id}>Edit</button>
                <button className="text-xs px-3 py-1 bg-brand-brown-600 text-white rounded-md hover:bg-brand-brown-700" onClick={()=>handleStylize(d.id)} disabled={!!d.ai_result_url || loading===d.id}>Stylize</button>
                <button className="text-xs px-3 py-1 bg-red-500 text-white rounded-md hover:bg-red-600" onClick={()=>handleDelete(d.id)} disabled={loading===d.id}>Delete</button>
                </>
              )}
              <button className="text-xs px-3 py-1 bg-brand-brown-50 text-brand-brown-800 rounded-md hover:bg-brand-brown-100" onClick={()=>downloadUrl(`http://localhost:8000/uploads/${d.image_url}`, d.image_url)} disabled={loading===d.id}>Download</button>
            </div>
            {loading===d.id && <div className="absolute inset-0 flex items-center justify-center bg-brand-brown-900/50 text-white text-xl font-bold rounded-lg z-10">Loading...</div>}
          </div>
        ))}
      </div>
    </div>
  );
}

export default function Home() {
  const [designs, setDesigns] = useState<Design[]>([]);
  const { user } = useAuth();
  const { showToast } = useToast();

  async function fetchGallery() {
    try {
      const res = await fetch("http://localhost:8000/api/v1/designs/list_uploaded", { credentials: "include" });
      const data = await res.json();
      setDesigns(data);
    } catch (err) {
      showToast("Could not load gallery", "error");
    }
  }

  useEffect(() => {
    if (user) fetchGallery();
    else setDesigns([]);
    // eslint-disable-next-line
  }, [user]);

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8 bg-gradient-to-br from-brand-light via-brand-cream to-brand-white py-16">
      <h1 className="text-5xl font-extrabold text-brand-brown-800 mb-4 text-center">Home Interior AI</h1>
      <p className="text-xl max-w-2xl text-center text-brand-brown-700 mb-10">
        Transform your room photos into Bangladeshi Nokshikata styled, minimalist, or futuristic interiors. Upload a photo, reimagine your space, and explore 2D/3D layouts – all powered by AI.
      </p>
      {!user && (
        <div className="p-8 rounded-lg bg-brand-brown-50 border border-brand-brown-100 mb-8 text-center text-brand-brown-700 font-semibold shadow-md">
          Please sign in to upload and view your designs.
        </div>
      )}
      {user && <FileUpload onUploadUrls={fetchGallery} />}
      {user && <Gallery designs={designs} onRefresh={fetchGallery} />}
    </main>
  );
}
