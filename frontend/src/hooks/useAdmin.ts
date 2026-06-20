import { useQuery } from '@tanstack/react-query'
import { getHealth, getAdminStats } from '../services/api'

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: getHealth,
    refetchInterval: 30000,
    staleTime: 10000,
  })
}

export function useAdminStats() {
  return useQuery({
    queryKey: ['admin-stats'],
    queryFn: getAdminStats,
    refetchInterval: 10000,
    staleTime: 5000,
  })
}
