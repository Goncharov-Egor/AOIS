"use client"

import { useState } from "react"
import { useQuery } from "@tanstack/react-query"
import { motion } from "framer-motion"
import { Zap, TrendingUp, RefreshCw } from "lucide-react"
import { Header } from "@/components/header"
import { Filters } from "@/components/filters"
import { OpportunityCard } from "@/components/opportunity-card"
import { OpportunitySkeletonGrid } from "@/components/opportunity-skeleton"
import { Button } from "@/components/ui/button"
import { getOpportunities, runPipeline } from "@/lib/api"

export default function HomePage() {
  const [category, setCategory] = useState<string | null>(null)
  const [minScore, setMinScore] = useState(0)
  const [isRunningPipeline, setIsRunningPipeline] = useState(false)

  const { data: opportunities, isLoading, refetch } = useQuery({
    queryKey: ["opportunities", category, minScore],
    queryFn: () => getOpportunities({ 
      category: category || undefined,
      min_score: minScore || undefined,
      limit: 50,
    }),
  })

  const handleRunPipeline = async () => {
    setIsRunningPipeline(true)
    try {
      await runPipeline()
      await refetch()
    } catch (error) {
      console.error("Pipeline error:", error)
    } finally {
      setIsRunningPipeline(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <h1 className="text-4xl md:text-5xl font-bold mb-4 bg-gradient-to-r from-violet-400 via-purple-400 to-indigo-400 bg-clip-text text-transparent">
            Opportunity Feed
          </h1>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            AI-мозг команды для поиска возможностей и серийного запуска продуктов.
            Каждый день — 5-10 свежих возможностей для быстрого старта.
          </p>
          
          <div className="flex items-center justify-center gap-6 mt-6 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <Zap className="h-4 w-4 text-amber-400" />
              <span>Скорость — наше оружие</span>
            </div>
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-emerald-400" />
              <span>От идеи до MVP за 1-3 дня</span>
            </div>
          </div>
        </motion.div>

        {/* Actions */}
        <div className="flex justify-end mb-6">
          <Button
            variant="outline"
            onClick={handleRunPipeline}
            disabled={isRunningPipeline}
            className="gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${isRunningPipeline ? "animate-spin" : ""}`} />
            {isRunningPipeline ? "Обновление..." : "Обновить данные"}
          </Button>
        </div>

        {/* Filters */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="mb-8"
        >
          <Filters
            category={category}
            minScore={minScore}
            onCategoryChange={setCategory}
            onMinScoreChange={setMinScore}
          />
        </motion.div>

        {/* Opportunities Grid */}
        {isLoading ? (
          <OpportunitySkeletonGrid />
        ) : opportunities && opportunities.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {opportunities.map((opportunity, index) => (
              <OpportunityCard
                key={opportunity.id}
                opportunity={opportunity}
                index={index}
              />
            ))}
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-16"
          >
            <p className="text-muted-foreground text-lg mb-4">
              Пока нет возможностей, соответствующих фильтрам
            </p>
            <Button variant="outline" onClick={() => {
              setCategory(null)
              setMinScore(0)
            }}>
              Сбросить фильтры
            </Button>
          </motion.div>
        )}
      </main>
    </div>
  )
}
