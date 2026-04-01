export interface Film {
  id: string;
  tmdb_id: number;
  title: string;
  original_title?: string;
  overview?: string;
  poster_path?: string;
  poster_url?: string;
  backdrop_path?: string;
  release_date?: string;
  runtime?: number;
  director?: string;
  genres?: string[];
  language?: string;
  cast_summary?: string;
  keywords?: string[];
  entry_count: number;
}

export interface FilmSearchResult {
  tmdb_id: number;
  title: string;
  original_title?: string;
  overview?: string;
  poster_path?: string;
  poster_url?: string;
  release_date?: string;
  release_year?: string;
  director?: string;
  genres?: string[];
  language?: string;
  runtime?: number;
  is_saved: boolean;
  saved_film_id?: string;
}

export interface Tag {
  id: string;
  name: string;
}

export interface LifeChapter {
  id: string;
  name: string;
  start_date?: string;
  end_date?: string;
}

export interface DiaryEntry {
  id: string;
  film_id: string;
  film?: Film;
  watched_on: string;
  short_note?: string;
  reflection_text?: string;
  what_stayed_with_you?: string;
  why_now?: string;
  watched_with?: string;
  location_note?: string;
  life_chapter_id?: string;
  life_chapter?: LifeChapter;
  rating?: number;
  rewatch_number: number;
  tags: Tag[];
  created_at: string;
}

export interface DiaryEntryCreate {
  film_id: string;
  watched_on: string;
  short_note?: string;
  reflection_text?: string;
  what_stayed_with_you?: string;
  why_now?: string;
  watched_with?: string;
  location_note?: string;
  life_chapter_id?: string;
  rating?: number;
  rewatch_number?: number;
  tag_names?: string[];
}

export interface Theme {
  name: string;
  score: number;
  evidence_film_titles: string[];
  evidence_snippets: string[];
}

export interface TasteCluster {
  label: string;
  film_titles: string[];
  entry_count: number;
  description?: string;
}

export interface PersonalRead {
  summary: string;
  supporting_films: string[];
  confidence: string;
}

export interface AnalysisSnapshot {
  id: string;
  generated_at: string;
  entry_count: number;
  recurring_themes: Theme[];
  taste_clusters: TasteCluster[];
  taste_shift_summary?: string;
  personal_read?: PersonalRead;
  is_stale: boolean;
}

export interface ResurfacedMemory {
  id: string;
  film_id?: string;
  diary_entry_id?: string;
  reason_type: string;
  module_key?: string;
  display_text: string;
  context_label?: string;
  film_title?: string;
  film_poster_url?: string;
  film_year?: string;
  entry_excerpt?: string;
  watched_on?: string;
}

export interface MemoryLaneModule {
  key: string;
  title: string;
  subtitle?: string;
  memories: ResurfacedMemory[];
}

export interface MemoryLane {
  modules: MemoryLaneModule[];
  generated_at?: string;
  is_stale?: boolean;
}
