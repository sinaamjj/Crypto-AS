import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  BarChart3, 
  TrendingUp, 
  TrendingDown, 
  DollarSign,
  Target,
  RefreshCw,
  Calendar,
  Award,
  AlertTriangle
} from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'

export function PerformanceTracker() {
  const [summary, setSummary] = useState({})
  const [performanceData, setPerformanceData] = useState([])
  const [outcomeData, setOutcomeData] = useState([])
  const [timeRange, setTimeRange] = useState('7')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchPerformanceData()
  }, [timeRange])

  const fetchPerformanceData = async () => {
    setLoading(true)
    try {
      const response = await fetch(`http://localhost:5003/api/kucoin/performance/summary?days=${timeRange}`)
      const data = await response.json()
      
      if (data.success) {
        setSummary(data.summary || {})
        
        // Generate mock performance data for charts
        const days = parseInt(timeRange)
        const mockPerformanceData = Array.from({ length: days }, (_, i) => ({
          date: new Date(Date.now() - (days - 1 - i) * 24 * 60 * 60 * 1000).toLocaleDateString(),
          pnl: (Math.random() - 0.4) * 8,
          signals: Math.floor(Math.random() * 5) + 1,
          winRate: Math.random() * 40 + 40
        }))
        setPerformanceData(mockPerformanceData)
        
        // Mock outcome distribution data
        const mockOutcomeData = [
          { name: 'TP1 Hit', value: 35, color: '#22c55e' },
          { name: 'TP2 Hit', value: 25, color: '#16a34a' },
          { name: 'TP3 Hit', value: 15, color: '#15803d' },
          { name: 'Stop Loss', value: 25, color: '#ef4444' }
        ]
        setOutcomeData(mockOutcomeData)
      }
    } catch (error) {
      console.error('Error fetching performance data:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(value)
  }

  const formatPercentage = (value) => {
    return `${value > 0 ? '+' : ''}${value.toFixed(2)}%`
  }

  const getPerformanceColor = (value) => {
    return value >= 0 ? 'text-green-600' : 'text-red-600'
  }

  const performanceCards = [
    {
      title: 'Total Signals',
      value: summary.total_signals || 0,
      icon: BarChart3,
      description: `Last ${timeRange} days`,
      color: 'text-blue-600'
    },
    {
      title: 'Win Rate',
      value: `${(summary.win_rate || 0).toFixed(1)}%`,
      icon: Target,
      description: 'Success percentage',
      color: 'text-purple-600'
    },
    {
      title: 'Total P&L',
      value: formatPercentage(summary.total_pnl_percent || 0),
      icon: DollarSign,
      description: 'Overall profit/loss',
      color: getPerformanceColor(summary.total_pnl_percent || 0)
    },
    {
      title: 'Average P&L',
      value: formatPercentage(summary.average_pnl_percent || 0),
      icon: TrendingUp,
      description: 'Per signal average',
      color: getPerformanceColor(summary.average_pnl_percent || 0)
    },
    {
      title: 'Best Signal',
      value: formatPercentage(summary.best_signal_pnl || 0),
      icon: Award,
      description: 'Highest performing',
      color: 'text-green-600'
    },
    {
      title: 'Worst Signal',
      value: formatPercentage(summary.worst_signal_pnl || 0),
      icon: AlertTriangle,
      description: 'Lowest performing',
      color: 'text-red-600'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-foreground">Performance Tracker</h2>
          <p className="text-muted-foreground">Analyze trading signal performance and statistics</p>
        </div>
        <div className="flex items-center space-x-2">
          <Select value={timeRange} onValueChange={setTimeRange}>
            <SelectTrigger className="w-32">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="7">7 days</SelectItem>
              <SelectItem value="14">14 days</SelectItem>
              <SelectItem value="30">30 days</SelectItem>
              <SelectItem value="90">90 days</SelectItem>
            </SelectContent>
          </Select>
          <Button onClick={fetchPerformanceData} disabled={loading}>
            <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
        </div>
      </div>

      {/* Performance Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {performanceCards.map((card, index) => (
          <Card key={index} className="hover:shadow-lg transition-shadow">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {card.title}
              </CardTitle>
              <card.icon className={`w-5 h-5 ${card.color}`} />
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${card.color}`}>{card.value}</div>
              <p className="text-xs text-muted-foreground mt-1">{card.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* P&L Trend Chart */}
        <Card>
          <CardHeader>
            <CardTitle>P&L Trend</CardTitle>
            <CardDescription>Daily profit/loss percentage over time</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip 
                  formatter={(value) => [`${value.toFixed(2)}%`, 'P&L']}
                  labelFormatter={(label) => `Date: ${label}`}
                />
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

      {/* Second Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Win Rate Trend */}
        <Card>
          <CardHeader>
            <CardTitle>Win Rate Trend</CardTitle>
            <CardDescription>Daily success rate percentage</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis domain={[0, 100]} />
                <Tooltip 
                  formatter={(value) => [`${value.toFixed(1)}%`, 'Win Rate']}
                />
                <Line 
                  type="monotone" 
                  dataKey="winRate" 
                  stroke="#22c55e" 
                  strokeWidth={2}
                  dot={{ fill: '#22c55e' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Outcome Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Outcome Distribution</CardTitle>
            <CardDescription>Signal outcomes breakdown</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={outcomeData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {outcomeData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  formatter={(value) => [`${value}%`, 'Percentage']}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex flex-wrap justify-center gap-4 mt-4">
              {outcomeData.map((entry, index) => (
                <div key={index} className="flex items-center space-x-2">
                  <div 
                    className="w-3 h-3 rounded-full" 
                    style={{ backgroundColor: entry.color }}
                  />
                  <span className="text-sm text-muted-foreground">{entry.name}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Performance Summary Table */}
      <Card>
        <CardHeader>
          <CardTitle>Performance Summary</CardTitle>
          <CardDescription>
            Detailed breakdown of signal performance metrics
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="space-y-2">
              <h4 className="font-medium text-foreground">Signal Outcomes</h4>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">TP1 Hit:</span>
                  <Badge variant="outline" className="text-green-600">35%</Badge>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">TP2 Hit:</span>
                  <Badge variant="outline" className="text-green-600">25%</Badge>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">TP3 Hit:</span>
                  <Badge variant="outline" className="text-green-600">15%</Badge>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Stop Loss:</span>
                  <Badge variant="outline" className="text-red-600">25%</Badge>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-foreground">Risk Metrics</h4>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Max Drawdown:</span>
                  <span className="text-red-600">-5.2%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Sharpe Ratio:</span>
                  <span className="text-foreground">1.45</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Profit Factor:</span>
                  <span className="text-green-600">1.8</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Recovery Factor:</span>
                  <span className="text-foreground">2.1</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-foreground">Time Analysis</h4>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Avg. Duration:</span>
                  <span className="text-foreground">4.2h</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Fastest Win:</span>
                  <span className="text-green-600">12m</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Longest Hold:</span>
                  <span className="text-foreground">18h</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Avg. SL Time:</span>
                  <span className="text-red-600">2.1h</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-foreground">Market Analysis</h4>
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Best Pair:</span>
                  <span className="text-foreground">ETH/USDT</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Most Active:</span>
                  <span className="text-foreground">BTC/USDT</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Long Signals:</span>
                  <span className="text-foreground">65%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Short Signals:</span>
                  <span className="text-foreground">35%</span>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

