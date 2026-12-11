import React, { useEffect, useState } from "react";
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  FileText,
  Link2,
  PlusCircle,
  Search,
  Trash2,
  Upload,
} from "lucide-react";
import { api } from "../api";
import type { StudyMaterial } from "../types";

interface Props {
  onTeachChapter: (materialId: number, chapterId: string, topic: string, subject: string) => void;
}

export const MaterialsPage: React.FC<Props> = ({ onTeachChapter }) => {
  const [materials, setMaterials] = useState<StudyMaterial[]>([]);
  const [search, setSearch] = useState("");
  const [subjectFilter, setSubjectFilter] = useState("All");
  const [loading, setLoading] = useState(true);

  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadSubject, setUploadSubject] = useState("Physics");
  const [uploading, setUploading] = useState(false);
  const [uploadFeedback, setUploadFeedback] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  const [modeTab, setModeTab] = useState<"file" | "url" | "notes">("file");
  const [urlInput, setUrlInput] = useState("");
  const [notesTopic, setNotesTopic] = useState("");
  const [notesBody, setNotesBody] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const items = await api.listMaterials(subjectFilter, search);
      setMaterials(items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [subjectFilter]);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setUploadFeedback(null);
    try {
      const res = await api.uploadMaterial(file, uploadTitle || file.name, uploadSubject);
      setUploadFeedback({
        type: res.extraction_status === "ready" ? "ok" : "err",
        text: res.extraction_message || "File processed.",
      });
      setUploadTitle("");
      await load();
    } catch (err) {
      setUploadFeedback({
        type: "err",
        text: err instanceof Error ? err.message : "Upload failed.",
      });
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  const handleUrlSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!urlInput.trim()) return;
    setUploading(true);
    setUploadFeedback(null);
    try {
      const res = await api.addUrlMaterial(urlInput.trim(), uploadTitle, uploadSubject);
      setUploadFeedback({
        type: res.extraction_status === "ready" ? "ok" : "err",
        text: res.extraction_message || "URL processed.",
      });
      setUrlInput("");
      setUploadTitle("");
      await load();
    } catch (err) {
      setUploadFeedback({
        type: "err",
        text: err instanceof Error ? err.message : "Could not load URL.",
      });
    } finally {
      setUploading(false);
    }
  };

  const handleNotesSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!notesTopic.trim()) return;
    setUploading(true);
    setUploadFeedback(null);
    try {
      await api.addTopicMaterial(uploadTitle || notesTopic, notesTopic, uploadSubject, notesBody);
      setUploadFeedback({ type: "ok", text: "Study notes saved and structured!" });
      setNotesTopic("");
      setNotesBody("");
      setUploadTitle("");
      await load();
    } catch (err) {
      setUploadFeedback({
        type: "err",
        text: err instanceof Error ? err.message : "Could not save topic notes.",
      });
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: number) => {
    await api.deleteMaterial(id);
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Material Library</h1>
          <p className="text-xs text-slate-600">
            Upload textbooks (PDF), page photos, educational URLs, or paste study notes. Answers stay grounded in your material.
          </p>
        </div>
      </div>

      {/* Upload & Import Panel */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap gap-2 border-b border-slate-100 pb-3">
          {[
            { id: "file" as const, label: "Upload PDF / Image", icon: <Upload className="h-3.5 w-3.5" /> },
            { id: "notes" as const, label: "Paste Notes / Topic", icon: <PlusCircle className="h-3.5 w-3.5" /> },
            { id: "url" as const, label: "Educational URL", icon: <Link2 className="h-3.5 w-3.5" /> },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setModeTab(tab.id)}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                modeTab === tab.id
                  ? "bg-indigo-600 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <input
            type="text"
            value={uploadTitle}
            onChange={(e) => setUploadTitle(e.target.value)}
            placeholder="Material Title (optional, e.g., PU Physics Chapter 5)"
            className="rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
          />
          <select
            value={uploadSubject}
            onChange={(e) => setUploadSubject(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm"
          >
            <option>Physics</option>
            <option>Mathematics</option>
            <option>Chemistry</option>
            <option>Computer Science</option>
            <option>Science</option>
            <option>General</option>
          </select>
        </div>

        {modeTab === "file" && (
          <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-indigo-200 bg-indigo-50/40 p-6 text-center transition hover:border-indigo-400">
            <Upload className="h-7 w-7 text-indigo-600" />
            <span className="mt-2 text-sm font-bold text-slate-800">
              {uploading ? "Extracting chapters & equations..." : "Click to choose a PDF or Image"}
            </span>
            <span className="mt-1 text-xs text-slate-500">
              Supports .pdf, .png, .jpg, .jpeg, .webp (up to 20 MB). Scanned/handwritten images require OCR/Gemini Vision.
            </span>
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.webp"
              onChange={handleFileChange}
              disabled={uploading}
              className="hidden"
            />
          </label>
        )}

        {modeTab === "url" && (
          <form onSubmit={handleUrlSubmit} className="flex flex-col gap-2 sm:flex-row">
            <input
              type="url"
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
              placeholder="https://en.wikipedia.org/wiki/Newton%27s_laws_of_motion"
              className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              required
            />
            <button
              type="submit"
              disabled={uploading}
              className="rounded-xl bg-indigo-600 px-5 py-2 text-sm font-bold text-white hover:bg-indigo-700"
            >
              {uploading ? "Fetching..." : "Import URL"}
            </button>
          </form>
        )}

        {modeTab === "notes" && (
          <form onSubmit={handleNotesSubmit} className="space-y-3">
            <input
              type="text"
              value={notesTopic}
              onChange={(e) => setNotesTopic(e.target.value)}
              placeholder="Topic name (e.g., Newton's Second Law)"
              className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
              required
            />
            <textarea
              rows={4}
              value={notesBody}
              onChange={(e) => setNotesBody(e.target.value)}
              placeholder="Paste textbook paragraphs, class notes, or formulas here..."
              className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={uploading}
              className="rounded-xl bg-indigo-600 px-5 py-2 text-sm font-bold text-white hover:bg-indigo-700"
            >
              {uploading ? "Saving..." : "Save & Structure Notes"}
            </button>
          </form>
        )}

        {uploadFeedback && (
          <div
            className={`flex items-start gap-2 rounded-xl border px-3.5 py-2.5 text-xs ${
              uploadFeedback.type === "ok"
                ? "border-emerald-200 bg-emerald-50 text-emerald-900"
                : "border-amber-200 bg-amber-50 text-amber-900"
            }`}
          >
            {uploadFeedback.type === "ok" ? (
              <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
            ) : (
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
            )}
            <span>{uploadFeedback.text}</span>
          </div>
        )}
      </section>

      {/* Search & Filter */}
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && load()}
            placeholder="Search uploaded PDFs, notes, or concepts..."
            className="w-full rounded-xl border border-slate-300 bg-white pl-9 pr-4 py-2 text-sm"
          />
        </div>
        <select
          value={subjectFilter}
          onChange={(e) => setSubjectFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm"
        >
          <option>All</option>
          <option>Physics</option>
          <option>Mathematics</option>
          <option>Chemistry</option>
          <option>Computer Science</option>
          <option>Science</option>
          <option>General</option>
        </select>
        <button
          type="button"
          onClick={load}
          className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
        >
          Search
        </button>
      </div>

      {/* Materials List */}
      {loading ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading your study materials...</div>
      ) : materials.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
          Your Material Library is empty. Upload a PDF textbook or paste notes above to start source-grounded lessons!
        </div>
      ) : (
        <div className="space-y-4">
          {materials.map((mat) => (
            <div key={mat.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <FileText className="h-4 w-4 text-indigo-600" />
                    <h3 className="text-base font-bold text-slate-900">{mat.title}</h3>
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700">
                      {mat.subject} · {mat.source_type.toUpperCase()}
                    </span>
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                        mat.extraction_status === "ready"
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-amber-100 text-amber-800"
                      }`}
                    >
                      {mat.extraction_status}
                    </span>
                  </div>
                  {mat.extraction_message && (
                    <p className="mt-1 text-xs text-slate-600">{mat.extraction_message}</p>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => handleDelete(mat.id)}
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                  title="Delete material"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>

              {mat.equations.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {mat.equations.slice(0, 5).map((eq, idx) => (
                    <span key={idx} className="rounded-md bg-indigo-50 px-2 py-0.5 font-mono text-[11px] text-indigo-800">
                      {eq}
                    </span>
                  ))}
                </div>
              )}

              {mat.chapters.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-100">
                  <div className="text-xs font-bold uppercase tracking-wide text-slate-500">
                    Extracted Chapters & Sections ({mat.chapters.length})
                  </div>
                  <div className="grid gap-2.5 md:grid-cols-2">
                    {mat.chapters.map((ch) => (
                      <div key={ch.id} className="flex flex-col justify-between rounded-xl border border-slate-200 bg-slate-50 p-3">
                        <div>
                          <div className="text-xs font-bold text-slate-900">
                            {ch.title} <span className="font-normal text-slate-500">(p.{ch.page_start}–{ch.page_end})</span>
                          </div>
                          <p className="mt-1 text-[11px] text-slate-600 line-clamp-2">{ch.summary}</p>
                        </div>
                        <button
                          type="button"
                          onClick={() => onTeachChapter(mat.id, ch.id, ch.title, mat.subject)}
                          className="mt-2.5 inline-flex items-center justify-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                        >
                          <BookOpen className="h-3.5 w-3.5" />
                          Teach This Chapter
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
