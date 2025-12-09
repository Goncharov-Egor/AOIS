"use client"

import Link from "next/link"
import { motion } from "framer-motion"
import { Signal, Database, CheckCircle2, Globe } from "lucide-react"
import { Card, CardContent, CardHeader } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import type { OpportunityListItem } from "@/types"
import { CATEGORY_LABELS, CATEGORY_COLORS } from "@/types"
import { formatRelativeTime, truncate } from "@/lib/utils"

interface OpportunityCardProps {
  opportunity: OpportunityListItem
  index: number
}

export function OpportunityCard({ opportunity, index }: OpportunityCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.05 }}
    >
      <Link href={`/opportunity/${opportunity.id}`}>
        <Card className="group relative overflow-hidden border-border/50 bg-card/50 backdrop-blur-sm transition-all duration-300 hover:border-primary/30 hover:bg-card/80 hover:shadow-lg hover:shadow-primary/5 card-glow cursor-pointer">
          <CardHeader className="pb-3">
            <div className="flex items-start justify-between gap-3">
              <h3 className="font-semibold text-lg leading-tight group-hover:text-primary transition-colors line-clamp-2">
                {opportunity.title}
              </h3>
              <div className="flex-shrink-0">
                <ScoreBadge score={opportunity.score_total} />
              </div>
            </div>
          </CardHeader>
          
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground line-clamp-3">
              {truncate(opportunity.summary, 180)}
            </p>
            
            <div className="flex flex-wrap gap-2">
              <Badge className={CATEGORY_COLORS[opportunity.category]}>
                {CATEGORY_LABELS[opportunity.category]}
              </Badge>
              
              {opportunity.geo && (
                <Badge variant="outline" className="gap-1">
                  <Globe className="h-3 w-3" />
                  {opportunity.geo}
                </Badge>
              )}
              
              {opportunity.has_spec && (
                <Badge variant="outline" className="gap-1 border-emerald-500/30 text-emerald-400">
                  <CheckCircle2 className="h-3 w-3" />
                  ТЗ готово
                </Badge>
              )}
            </div>
            
            <div className="flex items-center justify-between pt-2 border-t border-border/50">
              <div className="flex items-center gap-4 text-xs text-muted-foreground">
                <span className="flex items-center gap-1">
                  <Signal className="h-3 w-3" />
                  {opportunity.signals_count} сигналов
                </span>
                <span className="flex items-center gap-1">
                  <Database className="h-3 w-3" />
                  {opportunity.sources_count} источников
                </span>
              </div>
              
              <span className="text-xs text-muted-foreground">
                {formatRelativeTime(opportunity.created_at)}
              </span>
            </div>
          </CardContent>
        </Card>
      </Link>
    </motion.div>
  )
}

function ScoreBadge({ score }: { score: number }) {
  const getScoreColor = (s: number) => {
    if (s >= 4) return "bg-emerald-500/20 text-emerald-400 border-emerald-500/30"
    if (s >= 3) return "bg-amber-500/20 text-amber-400 border-amber-500/30"
    return "bg-slate-500/20 text-slate-400 border-slate-500/30"
  }
  
  return (
    <div className={`flex items-center justify-center w-12 h-12 rounded-xl border ${getScoreColor(score)}`}>
      <span className="text-lg font-bold">{score.toFixed(1)}</span>
    </div>
  )
}
