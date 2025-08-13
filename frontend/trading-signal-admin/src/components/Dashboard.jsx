import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  TrendingUp, 
  TrendingDown, 
  Wallet, 
  MessageSquare, 
  BarChart3,
  Activity,
  DollarSign,
  Users,
  RefreshCw
} from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'

export function Dashboard() {
  const [stats, setStats] = useState({
    totalSignals: 0,
    activeSignals: 0,
    winRate: 0,
    totalPnL: 0,
    trackedWallets: 0,
    telegramChannels: 0
  })
  const [recentSignals, setRecentSignals] = useState([])
  const [performanceData, setPerformanceData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    setLoading(true)
    try {
      // Fetch various statistics
      const [signalsRes, walletRes, telegramRes, performanceRes] = await Promise.all([
        fetch('http://localhost:5003/api/signals/statistics'),
        fetch('http://localhost:5003/api/tracker/statistics'),
        fetch('http://localhost:5003/api/telegram/statistics'),
        fetch('http://localhost:5003/api/kucoin/performance/summary')
      ])

      const signalsData = await signalsRes.json()
      const walletData = await walletRes.json()
      const telegramData = await telegramRes.json()
      const performanceData = await performanceRes.json()

      setStats({
        totalSignals: signalsData.statistics?.total_signals || 0,
        activeSignals: signalsData.statistics?.active_signals || 0,
        winRate: performanceData.summary?.win_rate || 0,
        totalPnL: performanceData.summary?.total_pnl_percent || 0,
        trackedWallets: walletData.statistics?.total_wallets || 0,
        telegramChannels: telegramData.statistics?.active_channels || 0
      })

      // Generate mock performance data for chart
      const mockPerformanceData = Array.from({ length: 7 }, (_, i) => ({
        date: new Date(Date.now() - (6 - i) * 24 * 60 * 60 * 1000).toLocaleDateString(),
        signals: Math.floor(Math.random() * 10) + 1,
        pnl: (Math.random() - 0.5) * 10
      }))
      setPerformanceData(mockPerformanceData)

      // Generate mock recent signals
      const mockSignals = [
        { id: 1, pair: 'BTC/USDT', type: 'LONG', status: 'ACTIVE', time: '2 min ago' },
        { id: 2, pair: 'ETH/USDT', type: 'SHORT', status: 'TP1_HIT', time: '15 min ago' },
        { id: 3, pair: 'SOL/USDT', type: 'LONG', status: 'SL_HIT', time: '1 hour ago' },
      ]
      setRecentSignals(mockSignals)

    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'ACTIVE': return 'bg-blue-500'
      case 'TP1_HIT':
      case 'TP2_HIT':
      case 'TP3_HIT': return 'bg-green-500'
      case 'SL_HIT': return 'bg-red-500'
      default: return 'bg-gray-500'
    }
  }

  const statCards = [
    {
      title: 'Total Signals',
      value: stats.totalSignals,
      icon: TrendingUp,
      description: 'All time signals generated',
      color: 'text-blue-600'
    },
    {
      title: 'Active Signals',
      value: stats.activeSignals,
      icon: Activity,
      description: 'Currently active signals',
      color: 'text-green-600'
    },
    {
      title: 'Win Rate',
      value: `${stats.winRate.toFixed(1)}%`,
      icon: BarChart3,
      description: 'Success rate of signals',
      color: 'text-purple-600'
    },
    {
      title: 'Total P&L',
      value: `${stats.totalPnL > 0 ? '+' : ''}${stats.totalPnL.toFixed(2)}%`,
      icon: DollarSign,
      description: 'Overall profit/loss',
      color: stats.totalPnL >= 0 ? 'text-green-600' : 'text-red-600'
    },
    {
      title: 'Tracked Wallets',
      value: stats.trackedWallets,
      icon: Wallet,
      description: 'Smart money wallets',
      color: 'text-orange-600'
    },
    {
      title: 'Telegram Channels',
      value: stats.telegramChannels,
      icon: MessageSquare,
      description: 'Active broadcast channels',
      color: 'text-cyan-600'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Dashboard</h2>
          <p className="text-muted-foreground">Overview of your trading signal system</p>
        </div>
        <Button onClick={fetchDashboardData} disabled={loading}>
          <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {statCards.map((stat, index) => (
          <Card key={index} className="hover:shadow-lg transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {stat.title}
              </CardTitle>
              <stat.icon className={`w-5 h-5 ${stat.color}`} />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{stat.value}</div>
              <p className="text-xs text-muted-foreground mt-1">{stat.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Performance Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Performance Trend</CardTitle>
            <CardDescription>Daily P&L over the last 7 days</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="pnl" 
                  stroke="hsl(var(--primary))" 
                  strokeWidth={2}
                  dot={{ fill: 'hsl(var(--primary))' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Signal Volume Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Signal Volume</CardTitle>
            <CardDescription>Number of signals generated daily</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="signals" fill="hsl(var(--primary))" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Recent Signals */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Signals</CardTitle>
          <CardDescription>Latest trading signals generated by the system</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentSignals.map((signal) => (
              <div key={signal.id} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center space-x-4">
                  <Badge variant="outline" className="font-mono">
                    {signal.pair}
                  </Badge>
                  <Badge variant={signal.type === 'LONG' ? 'default' : 'secondary'}>
                    {signal.type}
                  </Badge>
                  <Badge className={`${getStatusColor(signal.status)} text-white`}>
                    {signal.status}
                  </Badge>
                </div>
                <div className="text-sm text-muted-foreground">
                  {signal.time}
                </div>
              </div>
            ))}
            {recentSignals.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">
                No recent signals found
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

