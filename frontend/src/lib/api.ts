import type {
  Film,
  FilmSearchResult,
  DiaryEntry,
  DiaryEntryCreate,
  AnalysisSnapshot,
  MemoryLane,
  Tag,
  LifeChapter,
} from "@/types";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}/api${path}`, {
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });
  if (!res.ok) {
    const error = await res.text().catch(() => "Request failed");
    throw new Error(error);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

// Search
export const searchMovies = (q: string, page = 1): Promise<FilmSearchResult[]> =>
  request(`/search/movies?q=${encodeURIComponent(q)}&page=${page}`);

// Semantic search over the local film index (no TMDb call)
export const searchSemantic = (q: string, limit = 20): Promise<FilmSearchResult[]> =>
  request(`/search/semantic?q=${encodeURIComponent(q)}&limit=${limit}`);

// Films
export const saveFilm = (tmdb_id: number): Promise<Film> =>
  request("/films/", { method: "POST", body: JSON.stringify({ tmdb_id }) });

export const listArchive = (sort = "recently_watched"): Promise<Film[]> =>
  request(`/films/?sort=${sort}`);

export const getFilm = (id: string): Promise<Film> => request(`/films/${id}`);

export const getFilmEntries = (filmId: string): Promise<DiaryEntry[]> =>
  request(`/films/${filmId}/entries`);

// Diary
export const createEntry = (data: DiaryEntryCreate): Promise<DiaryEntry> =>
  request("/diary/", { method: "POST", body: JSON.stringify(data) });

export const updateEntry = (id: string, data: Partial<DiaryEntryCreate>): Promise<DiaryEntry> =>
  request(`/diary/${id}`, { method: "PUT", body: JSON.stringify(data) });

export const deleteEntry = (id: string): Promise<void> =>
  request(`/diary/${id}`, { method: "DELETE" });

export const getEntry = (id: string): Promise<DiaryEntry> => request(`/diary/${id}`);

export const listEntries = (): Promise<DiaryEntry[]> => request("/diary/");

export const listTags = (): Promise<Tag[]> => request("/diary/tags");

export const listLifeChapters = (): Promise<LifeChapter[]> => request("/diary/chapters");

export const createLifeChapter = (data: { name: string; start_date?: string; end_date?: string }): Promise<LifeChapter> =>
  request("/diary/chapters", { method: "POST", body: JSON.stringify(data) });

// Memory Lane
export const getMemoryLane = (): Promise<MemoryLane> => request("/memory-lane/");

// Taste
export const getTaste = (): Promise<AnalysisSnapshot | null> => request("/taste/");

export const generateAnalysis = (): Promise<{ status: string }> =>
  request("/taste/generate", { method: "POST" });
