export type OpportunityCategory =
  | "regulatory"
  | "geo"
  | "competitor"
  | "arbitrage"
  | "trend"
  | "underserved"
  | "pain"
  | "tender"

export type OpportunityStatus = "new" | "in_review" | "selected" | "rejected"

export interface OpportunityListItem {
  id: string
  title: string
  summary: string
  category: OpportunityCategory
  geo: string | null
  score_total: number
  score_support: number
  signals_count: number
  sources_count: number
  created_at: string
  has_spec: boolean
}

export interface StorySummary {
  id: string
  story_key: string
  title: string
  segment: string | null
  geo: string | null
  first_seen_at: string
  last_seen_at: string
  signals_count: number
  sources_count: number
}

export interface RawItemSummary {
  id: string
  title: string
  source_name: string
  published_at: string | null
  url: string | null
}

export interface OpportunityDetail {
  id: string
  title: string
  summary: string
  problem: string
  suggested_solution: string
  target_segment: string
  geo: string | null
  category: OpportunityCategory
  score_speed: number
  score_complexity: number
  score_market_size: number
  score_risk: number
  score_support: number
  score_total: number
  status: OpportunityStatus
  created_at: string
  updated_at: string
  has_spec: boolean
  story: StorySummary
  raw_items: RawItemSummary[]
}

export interface Spec {
  id: string
  opportunity_id: string
  problem: string
  solution_idea: string
  target_user: string
  mvp_scope: string
  tech_stack_hint: string
  success_metrics: string
  risks: string
  gtm_plan: string
  generated_at: string
}

export const CATEGORY_LABELS: Record<OpportunityCategory, string> = {
  regulatory: "Регуляторика",
  geo: "Гео-рынки",
  competitor: "Конкуренты",
  arbitrage: "Арбитраж",
  trend: "Тренды",
  underserved: "Недообслуженные",
  pain: "Боли",
  tender: "Тендеры",
}

export const CATEGORY_COLORS: Record<OpportunityCategory, string> = {
  regulatory: "bg-violet-500/20 text-violet-400 border-violet-500/30",
  geo: "bg-cyan-500/20 text-cyan-400 border-cyan-500/30",
  competitor: "bg-orange-500/20 text-orange-400 border-orange-500/30",
  arbitrage: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
  trend: "bg-pink-500/20 text-pink-400 border-pink-500/30",
  underserved: "bg-indigo-500/20 text-indigo-400 border-indigo-500/30",
  pain: "bg-red-500/20 text-red-400 border-red-500/30",
  tender: "bg-amber-500/20 text-amber-400 border-amber-500/30",
}
