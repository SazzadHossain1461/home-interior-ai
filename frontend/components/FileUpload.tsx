"use client";

import React, { useState } from "react";

const STYLES = [
  "uploaded", "traditional", "minimal", "cyberpunk", "scandi"
];
const MAX_SIZE_MB = 5;

interface FileUploadProps {
  onUploadUrls?: (urls: string[]) => void;
}

export default function FileUpload({ onUploadUrls }: FileUploadProps) {
  const [files, setFiles] = useState<File[]>([]);
  const [previews, setPreviews] = useState<string[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number[]>([]);
  const [response, setResponse] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [style, setStyle] = useState("uploaded");

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    setResponse(null);
    setError(null);
    setFiles([]);
    setPreviews([]);
    setUploadProgress([]);
    const input = e.target;
    if (!input.files) return;
    const newFiles: File[] = Array.from(input.files);
    // Validate files
    for (const f of newFiles) {
      if (!f.type.startsWith("image/")) {
        setError("All files must be images.");
        return;
      }
      if (f.size > MAX_SIZE_MB * 1024 * 1024) {
        setError(`Images must be ≤ ${MAX_SIZE_MB} MB each.`);
        return;
      }
    }
    setFiles(newFiles);
    setPreviews(newFiles.map(f => URL.createObjectURL(f)));
    setUploadProgress(newFiles.map(() => 0));
  }

  function uploadFileWithProgress(file: File, onProgress: (percent: number) => void): Promise<string> {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append("image", file);
      formData.append("title", title);
      formData.append("description", description);
      formData.append("style", style);
      xhr.open("POST", "http://localhost:8000/api/v1/designs/upload");
      xhr.withCredentials = true;
      xhr.upload.onprogress = (evt) => {
        if (evt.lengthComputable) {
          onProgress(Math.round((evt.loaded / evt.total) * 100));
        }
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            const data = JSON.parse(xhr.responseText);
            resolve(data.image_url || "");
          } catch {
            resolve("");
          }
        } else {
          let detail = "Upload failed.";
          try {
            detail = JSON.parse(xhr.responseText).detail;
          } catch {}
          reject(detail);
        }
      };
      xhr.onerror = () => reject("Network error.");
      xhr.send(formData);
    });
  }

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!files.length || error) return;
    setUploading(true);
    setResponse(null);
    setError(null);
    let uploadedUrls: string[] = [];
    let progressArr = files.map(() => 0);
    setUploadProgress(progressArr);
    try {
      for (let i = 0; i < files.length; i++) {
        await uploadFileWithProgress(files[i], (percent) => {
          progressArr[i] = percent;
          setUploadProgress([...progressArr]);
        })
          .then(url => {
            uploadedUrls.push(url);
            progressArr[i] = 100;
            setUploadProgress([...progressArr]);
          })
          .catch(detail => {
            setError(detail);
            throw new Error(detail);
          });
      }
      setResponse("All images uploaded!");
      setFiles([]);
      setPreviews([]);
      setUploadProgress([]);
      setTitle("");
      setDescription("");
      setStyle("uploaded");
      if (onUploadUrls) onUploadUrls(uploadedUrls);
    } catch {}
    setUploading(false);
  }

  return (
    <form className="w-full max-w-lg mx-auto p-8 bg-brand-light rounded-xl shadow-lg border border-brand-brown-200 flex flex-col gap-5" onSubmit={handleUpload}>
      <label className="font-semibold text-lg text-brand-brown-800">Upload room photos or floorplans:</label>
      <input
        type="file"
        accept="image/*"
        multiple
        onChange={handleChange}
        className="border-2 border-dashed border-brand-brown-200 p-4 rounded-lg bg-brand-brown-50 hover:bg-brand-brown-100 cursor-pointer"
        disabled={uploading}
      />
      <label className="block text-sm font-medium">Title:
        <input className="border border-brand-brown-200 w-full rounded-md px-3 py-2 mt-1 bg-brand-white" type="text" value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. Bedroom, Living Room" maxLength={80} disabled={uploading} />
      </label>
      <label className="block text-sm font-medium">Description:
        <input className="border border-brand-brown-200 w-full rounded-md px-3 py-2 mt-1 bg-brand-white" type="text" value={description} onChange={e => setDescription(e.target.value)} placeholder="Details or notes" maxLength={180} disabled={uploading} />
      </label>
      <label className="block text-sm font-medium">Style:
        <select className="border border-brand-brown-200 w-full rounded-md px-3 py-2 mt-1 bg-brand-white" value={style} onChange={e => setStyle(e.target.value)} disabled={uploading}>
          {STYLES.map(s => <option key={s}>{s}</option>)}
        </select>
      </label>
      {error && <div className="text-red-600 text-sm mt-2">{error}</div>}
      {previews.length > 0 && !error && (
        <div className="flex flex-wrap gap-4 justify-center mt-2">
          {previews.map((url, i) => (
            <div key={i} className="relative">
              <img src={url} alt={"Preview " + (i+1)} className="h-28 object-contain rounded-lg border-2 border-brand-brown-100" />
              {uploading && (
                <div className="absolute inset-0 flex items-end justify-center bg-brand-brown-900/40 rounded-lg">
                  <div className="w-11/12 mb-1 h-2 bg-brand-brown-200 rounded-full overflow-hidden">
                    <div className="h-2 bg-brand-brown-700 rounded-full transition-all duration-200" style={{width: `${uploadProgress[i] || 0}%`}} />
                  </div>
                  <span className="absolute bottom-0 right-1 text-xs text-white font-semibold">{uploadProgress[i] || 0}%</span>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
      <button
        type="submit"
        className="bg-brand-brown-800 text-white py-3 px-4 rounded-lg shadow-md mt-4 disabled:opacity-50 font-semibold text-lg hover:bg-brand-brown-900"
        disabled={!files.length || !!error || uploading}
      >
        {uploading ? `Uploading (${files.length})...` : `Upload (${files.length})`}
      </button>
      {response && <div className="text-center text-brand-brown-700 font-semibold">{response}</div>}
    </form>
  );
}
