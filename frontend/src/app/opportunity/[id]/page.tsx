"use client"

import { useState } from "react"
import { useParams } from "next/navigation"
import Link from "next/link"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { motion } from "framer-motion"
import {
  ArrowLeft,
  Globe,
  Signal,
  Database,
  Calendar,
  ExternalLink,
  Sparkles,
  CheckCircle2,
  Loader2,
  Target,
  Lightbulb,
  Users,
  Rocket,
  Code,
  BarChart3,
  AlertTriangle,
  TrendingUp,
} from "lucide-react"
import { Header } from "@/components/header"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { getOpportunity, getSpec, generateSpec } from "@/lib/api"
import { CATEGORY_LABELS, CATEGORY_COLORS } from "@/types"
import { formatDate, formatRelativeTime } from "@/lib/utils"
import type { Spec } from "@/types"

export default function OpportunityPage() {
  const params = useParams()
  const id = params.id as string
  const queryClient = useQueryClient()

  const { data: opportunity, isLoading } = useQuery({
    queryKey: ["opportunity", id],
    queryFn: () => getOpportunity(id),
  })

  const { data: spec, isLoading: isLoadingSpec } = useQuery({
    queryKey: ["spec", id],
    queryFn: () => getSpec(id),
    enabled: !!opportunity?.has_spec,
    retry: false,
  })

  const generateSpecMutation = useMutation({
    mutationFn: () => generateSpec(id),
    onSuccess: (data) => {
      queryClient.setQueryData(["spec", id], data)
      queryClient.invalidateQueries({ queryKey: ["opportunity", id] })
    },
  })

  if (isLoading) {
    return (
      <div className="min-h-screen bg-background">
        <Header />
        <main className="container mx-auto px-4 py-8">
          <OpportunityDetailSkeleton />
        </main>
      </div>
    )
  }

  if (!opportunity) {
    return (
      <div className="min-h-screen bg-background">
        <Header />
        <main className="container mx-auto px-4 py-8 text-center">
          <p className="text-muted-foreground">Возможность не найдена</p>
          <Link href="/">
            <Button variant="outline" className="mt-4">
              Вернуться к ленте
            </Button>
          </Link>
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        {/* Back Button */}
        <Link href="/" className="inline-flex items-center gap-2 text-muted-foreground hover:text-foreground mb-6 transition-colors">
          <ArrowLeft className="h-4 w-4" />
          Назад к ленте
        </Link>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Header */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
                <CardHeader>
                  <div className="flex flex-wrap items-start gap-3 mb-4">
                    <Badge className={CATEGORY_COLORS[opportunity.category]}>
                      {CATEGORY_LABELS[opportunity.category]}
                    </Badge>
                    {opportunity.geo && (
                      <Badge variant="outline" className="gap-1">
                        <Globe className="h-3 w-3" />
                        {opportunity.geo}
                      </Badge>
                    )}
                    <ScoreBadge score={opportunity.score_total} />
                  </div>
                  <CardTitle className="text-2xl">{opportunity.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-muted-foreground">{opportunity.summary}</p>
                </CardContent>
              </Card>
            </motion.div>

            {/* Scoring */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="text-lg">Скоринг</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                    <ScoreBar label="Скорость" value={opportunity.score_speed} />
                    <ScoreBar label="Сложность" value={6 - opportunity.score_complexity} inverted />
                    <ScoreBar label="Рынок" value={opportunity.score_market_size} />
                    <ScoreBar label="Риск" value={6 - opportunity.score_risk} inverted />
                    <ScoreBar label="Сигналы" value={opportunity.score_support} />
                  </div>
                </CardContent>
              </Card>
            </motion.div>

            {/* Problem & Solution */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="text-lg">Проблема и решение</CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div>
                    <h4 className="font-medium mb-2 flex items-center gap-2">
                      <Target className="h-4 w-4 text-red-400" />
                      Проблема
                    </h4>
                    <p className="text-muted-foreground">{opportunity.problem}</p>
                  </div>
                  <div>
                    <h4 className="font-medium mb-2 flex items-center gap-2">
                      <Lightbulb className="h-4 w-4 text-amber-400" />
                      Предлагаемое решение
                    </h4>
                    <p className="text-muted-foreground">{opportunity.suggested_solution}</p>
                  </div>
                  <div>
                    <h4 className="font-medium mb-2 flex items-center gap-2">
                      <Users className="h-4 w-4 text-blue-400" />
                      Целевой сегмент
                    </h4>
                    <p className="text-muted-foreground">{opportunity.target_segment}</p>
                  </div>
                </CardContent>
              </Card>
            </motion.div>

            {/* Spec Section */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm overflow-hidden">
                <CardHeader className="border-b border-border/50">
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Sparkles className="h-5 w-5 text-violet-400" />
                    Техническое задание на MVP
                  </CardTitle>
                </CardHeader>
                <CardContent className="pt-6">
                  {spec ? (
                    <SpecContent spec={spec} />
                  ) : generateSpecMutation.isPending ? (
                    <SpecGenerating />
                  ) : (
                    <div className="text-center py-8">
                      <p className="text-muted-foreground mb-6">
                        Сгенерируйте детальное ТЗ на MVP с помощью AI
                      </p>
                      <Button
                        variant="glow"
                        size="lg"
                        onClick={() => generateSpecMutation.mutate()}
                        className="gap-2"
                      >
                        <Sparkles className="h-5 w-5" />
                        Сгенерировать ТЗ на MVP
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            </motion.div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Story Context */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="text-lg">История</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <p className="font-medium">{opportunity.story.title}</p>
                    <p className="text-sm text-muted-foreground mt-1">
                      {opportunity.story.segment && `${opportunity.story.segment} · `}
                      {opportunity.story.geo}
                    </p>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <Signal className="h-4 w-4" />
                      <span>{opportunity.story.signals_count} сигналов</span>
                    </div>
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <Database className="h-4 w-4" />
                      <span>{opportunity.story.sources_count} источников</span>
                    </div>
                  </div>
                  
                  <div className="text-sm text-muted-foreground">
                    <div className="flex items-center gap-2">
                      <Calendar className="h-4 w-4" />
                      <span>
                        {formatDate(opportunity.story.first_seen_at)} — {formatDate(opportunity.story.last_seen_at)}
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>

            {/* Sources */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="text-lg">Первоисточники</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {opportunity.raw_items.map((item) => (
                      <div key={item.id} className="text-sm">
                        <div className="flex items-start justify-between gap-2">
                          <div className="flex-1 min-w-0">
                            <p className="font-medium truncate">{item.title}</p>
                            <p className="text-muted-foreground text-xs mt-1">
                              {item.source_name}
                              {item.published_at && ` · ${formatRelativeTime(item.published_at)}`}
                            </p>
                          </div>
                          {item.url && (
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-muted-foreground hover:text-foreground transition-colors"
                            >
                              <ExternalLink className="h-4 w-4" />
                            </a>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </div>
      </main>
    </div>
  )
}

function ScoreBadge({ score }: { score: number }) {
  const getScoreColor = (s: number) => {
    if (s >= 4) return "bg-emerald-500/20 text-emerald-400 border-emerald-500/30"
    if (s >= 3) return "bg-amber-500/20 text-amber-400 border-amber-500/30"
    return "bg-slate-500/20 text-slate-400 border-slate-500/30"
  }
  
  return (
    <div className={`flex items-center justify-center px-3 py-1 rounded-full border ${getScoreColor(score)}`}>
      <span className="text-sm font-bold">{score.toFixed(1)}</span>
    </div>
  )
}

function ScoreBar({ label, value, inverted }: { label: string; value: number; inverted?: boolean }) {
  const percentage = (value / 5) * 100
  
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs">
        <span className="text-muted-foreground">{label}</span>
        <span className="font-medium">{value}/5</span>
      </div>
      <div className="h-2 bg-muted rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all ${
            value >= 4 ? "bg-emerald-500" : value >= 3 ? "bg-amber-500" : "bg-slate-500"
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  )
}

function SpecContent({ spec }: { spec: Spec }) {
  const sections = [
    { icon: Target, title: "Проблема", content: spec.problem, color: "text-red-400" },
    { icon: Lightbulb, title: "Идея решения", content: spec.solution_idea, color: "text-amber-400" },
    { icon: Users, title: "Целевой пользователь", content: spec.target_user, color: "text-blue-400" },
    { icon: Rocket, title: "MVP Scope", content: spec.mvp_scope, color: "text-violet-400" },
    { icon: Code, title: "Tech Stack", content: spec.tech_stack_hint, color: "text-cyan-400" },
    { icon: BarChart3, title: "Метрики успеха", content: spec.success_metrics, color: "text-emerald-400" },
    { icon: AlertTriangle, title: "Риски", content: spec.risks, color: "text-orange-400" },
    { icon: TrendingUp, title: "GTM План", content: spec.gtm_plan, color: "text-pink-400" },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
        <span>ТЗ сгенерировано {formatRelativeTime(spec.generated_at)}</span>
      </div>
      
      {sections.map(({ icon: Icon, title, content, color }) => (
        <div key={title}>
          <h4 className="font-medium mb-2 flex items-center gap-2">
            <Icon className={`h-4 w-4 ${color}`} />
            {title}
          </h4>
          <div className="text-muted-foreground whitespace-pre-wrap text-sm">
            {content}
          </div>
        </div>
      ))}
    </div>
  )
}

function SpecGenerating() {
  return (
    <div className="space-y-4 py-8">
      <div className="flex items-center justify-center gap-3">
        <Loader2 className="h-6 w-6 animate-spin text-violet-400" />
        <span className="text-muted-foreground">Генерация ТЗ...</span>
      </div>
      <div className="space-y-3">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="space-y-2">
            <Skeleton className="h-4 w-32" />
            <Skeleton className="h-16 w-full" />
          </div>
        ))}
      </div>
    </div>
  )
}

function OpportunityDetailSkeleton() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <div className="lg:col-span-2 space-y-6">
        <Card className="border-border/50 bg-card/50">
          <CardHeader>
            <div className="flex gap-2 mb-4">
              <Skeleton className="h-6 w-24 rounded-full" />
              <Skeleton className="h-6 w-16 rounded-full" />
            </div>
            <Skeleton className="h-8 w-3/4" />
          </CardHeader>
          <CardContent>
            <Skeleton className="h-20 w-full" />
          </CardContent>
        </Card>
        
        <Card className="border-border/50 bg-card/50">
          <CardHeader>
            <Skeleton className="h-6 w-32" />
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-5 gap-4">
              {Array.from({ length: 5 }).map((_, i) => (
                <Skeleton key={i} className="h-12 w-full" />
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
      
      <div className="space-y-6">
        <Card className="border-border/50 bg-card/50">
          <CardHeader>
            <Skeleton className="h-6 w-24" />
          </CardHeader>
          <CardContent className="space-y-4">
            <Skeleton className="h-16 w-full" />
            <Skeleton className="h-8 w-full" />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
