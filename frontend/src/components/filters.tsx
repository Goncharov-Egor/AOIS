"use client"

import { Filter } from "lucide-react"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { CATEGORY_LABELS, type OpportunityCategory } from "@/types"

interface FiltersProps {
  category: string | null
  minScore: number
  onCategoryChange: (category: string | null) => void
  onMinScoreChange: (score: number) => void
}

const categories: OpportunityCategory[] = [
  "regulatory",
  "geo",
  "competitor",
  "arbitrage",
  "trend",
  "underserved",
  "pain",
  "tender",
]

export function Filters({
  category,
  minScore,
  onCategoryChange,
  onMinScoreChange,
}: FiltersProps) {
  return (
    <div className="flex flex-wrap items-center gap-4 p-4 rounded-2xl bg-card/50 border border-border/50 backdrop-blur-sm">
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <Filter className="h-4 w-4" />
        <span>Фильтры:</span>
      </div>
      
      <div className="flex-1 flex flex-wrap items-center gap-4">
        <div className="w-48">
          <Select
            value={category || "all"}
            onValueChange={(value) => onCategoryChange(value === "all" ? null : value)}
          >
            <SelectTrigger>
              <SelectValue placeholder="Все категории" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Все категории</SelectItem>
              {categories.map((cat) => (
                <SelectItem key={cat} value={cat}>
                  {CATEGORY_LABELS[cat]}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        
        <div className="flex items-center gap-3 min-w-[200px]">
          <span className="text-sm text-muted-foreground whitespace-nowrap">
            Мин. скор:
          </span>
          <Slider
            value={[minScore]}
            onValueChange={([value]) => onMinScoreChange(value)}
            min={0}
            max={5}
            step={0.5}
            className="w-32"
          />
          <span className="text-sm font-medium w-8">{minScore}</span>
        </div>
      </div>
    </div>
  )
}
