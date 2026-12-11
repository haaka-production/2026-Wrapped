export interface SyncJob {
  id: string;
  connection_id: string;
  platform: string;
  year: number;
  status: "queued" | "running" | "succeeded" | "failed" | "dead_letter";
  attempts: number;
  error_summary: string | null;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
}

export interface MonthlyActivityPoint {
  month: number;
  label: string;
  count: number | null;
}

export interface LanguageStat {
  language: string;
  count: number;
  percentage: number;
}

export interface PlatformCoverage {
  platform: string;
  username: string | null;
  historical_coverage: string;
  last_synced_at: string | null;
  events_captured: number;
  is_user_provided: boolean;
}

export interface YearlyAnalytics {
  year: number;
  generated_at: string;
  data_completeness: number;
  summary: {
    total_contributions: number | null;
    problems_solved: number | null;
    repositories_created: number | null;
    pull_requests_merged: number | null;
    deployments: number | null;
    articles_published: number | null;
  };
  coverage: PlatformCoverage[];
  lifetime_stats: Record<
    string,
    {
      kind: string;
      period_key: string;
      metrics: Record<string, number | string | null>;
    }
  >;
  top_languages: LanguageStat[];
  top_platforms: { platform: string; events: number }[];
  monthly_activity: MonthlyActivityPoint[];
  most_active_month: MonthlyActivityPoint | null;
  achievements: {
    id: string;
    title: string;
    description: string;
    platform: string;
    is_verified: boolean;
  }[];
  developer_personality: {
    title: string;
    reason: string;
  };
}

export interface WrappedSlide {
  id: string;
  type: string;
  title: string;
  subtitle: string | null;
  available: boolean;
  data: Record<string, unknown>;
}

export interface WrappedSession {
  id: string;
  year: number;
  slug: string;
  visibility: "public" | "private";
  status: string;
  story: WrappedSlide[];
  data_completeness: number;
  generated_at: string;
}

export interface WrappedShareResponse {
  year: number;
  share_token: string;
  share_url: string;
  expires_at: string;
}

export interface PublicWrapped {
  year: number;
  slug: string;
  story: WrappedSlide[];
  data_completeness: number;
  generated_at: string;
}
